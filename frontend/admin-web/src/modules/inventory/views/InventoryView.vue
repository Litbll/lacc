<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { useRouter } from 'vue-router'
import { deliveryPointsApi } from '@/api/modules/deliveryPoints'
import { inventoryApi, type InventoryAdjustRequest } from '@/api/modules/inventory'
import { productsApi } from '@/api/modules/products'
import type { DeliveryPoint, DeliveryPointInventoryRow, InventoryFlow, Product } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
const points = ref<DeliveryPoint[]>([])
const products = ref<Product[]>([])
const router = useRouter()
const { can } = usePermissions()
const canRead = computed(() => can('inventory:read'))
const canAdjust = computed(() => can('inventory:adjust'))
const pointId = ref<number | null>(null)
const inventory = ref<DeliveryPointInventoryRow[]>([])
const flows = ref<InventoryFlow[]>([])
const loadingInventory = ref(false)
const loadingFlows = ref(false)
const adjustOpen = ref(false)
const adjustForm = reactive<InventoryAdjustRequest>({
  delivery_point_id: 0,
  product_id: 0,
  type: 'in',
  quantity: 1,
  remarks: '',
})
const availableByProductId = computed(() => {
  const map = new Map<number, number>()
  for (const row of inventory.value) {
    map.set(row.product_id, Number(row.on_hand) - Number(row.reserved))
  }
  return map
})
async function loadBase() {
  if (!canRead.value) return
  try {
    points.value = await deliveryPointsApi.list({ limit: 500, offset: 0 })
    products.value = await productsApi.list({ limit: 500, offset: 0 })
    const firstPoint = points.value[0]
    if (pointId.value == null && firstPoint) {
      pointId.value = firstPoint.id
    }
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '初始化失败')
  }
}
async function loadInventory() {
  if (!canRead.value) {
    inventory.value = []
    return
  }
  if (pointId.value == null) {
    ElMessage.warning('请先选择配送点')
    return
  }
  loadingInventory.value = true
  try {
    inventory.value = await inventoryApi.listPointInventory(pointId.value)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载库存失败')
  } finally {
    loadingInventory.value = false
  }
}
async function loadFlows() {
  if (!canRead.value) {
    flows.value = []
    return
  }
  if (pointId.value == null) return
  loadingFlows.value = true
  try {
    flows.value = await inventoryApi.listFlows({ delivery_point_id: pointId.value, limit: 200, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载流水失败')
  } finally {
    loadingFlows.value = false
  }
}
watch(
  () => pointId.value,
  async () => {
    await loadInventory()
    await loadFlows()
  },
)
function openAdjust(type: 'in' | 'out' | 'adjust', row?: DeliveryPointInventoryRow) {
  if (!canAdjust.value) {
    ElMessage.warning('当前账号没有库存调整权限')
    return
  }
  if (pointId.value == null) {
    ElMessage.warning('请先选择配送点')
    return
  }
  if (!products.value.length) {
    ElMessage.warning('请先在【商品管理】创建商品')
    router.push({ name: 'products' })
    return
  }
  adjustForm.delivery_point_id = pointId.value
  adjustForm.type = type
  adjustForm.quantity = 1
  adjustForm.remarks = ''
  adjustForm.product_id = row?.product_id ?? (products.value[0]?.id || 0)
  adjustOpen.value = true
}
async function refreshAll() {
  await loadInventory()
  await loadFlows()
}
function flowTagType(flowType: string): 'success' | 'warning' | 'info' | 'danger' {
  switch (flowType) {
    case 'in':
      return 'success'
    case 'out':
      return 'danger'
    case 'reserve':
      return 'warning'
    case 'release':
      return 'info'
    case 'adjust':
      return 'info'
    default:
      return 'info'
  }
}
function flowText(flowType: string): string {
  switch (flowType) {
    case 'in':
      return '入库'
    case 'out':
      return '出库'
    case 'reserve':
      return '预占'
    case 'release':
      return '释放'
    case 'adjust':
      return '调整'
    default:
      return flowType
  }
}
async function submitAdjust() {
  if (!canAdjust.value) {
    ElMessage.warning('当前账号没有库存调整权限')
    return
  }
  if (!adjustForm.delivery_point_id || !adjustForm.product_id) {
    ElMessage.warning('请选择配送点与商品')
    return
  }
  try {
    await inventoryApi.adjust({
      ...adjustForm,
      quantity: Number(adjustForm.quantity),
      remarks: adjustForm.remarks?.trim() || undefined,
    })
    ElMessage.success('已提交')
    adjustOpen.value = false
    await loadInventory()
    await loadFlows()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}
onMounted(async () => {
  await loadBase()
  await loadInventory()
  await loadFlows()
})
</script>
<template>
  <div class="grid">
    <el-card class="card">
      <template #header>
        <div class="header">
          <div class="title">库存系统</div>
          <div class="actions">
            <el-select v-model="pointId" placeholder="选择配送点" style="width: 260px">
              <el-option v-for="p in points" :key="p.id" :label="`${p.name} (#${p.id})`" :value="p.id" />
            </el-select>
            <el-button class="btn-refresh" @click="refreshAll">刷新库存</el-button>
            <el-button
              class="btn-new"
              :disabled="pointId == null || !products.length || !canAdjust"
              @click="openAdjust('in')"
            >
              手动入库
            </el-button>
          </div>
        </div>
      </template>
      <el-table :data="inventory" stripe v-loading="loadingInventory" class="table">
        <el-table-column prop="product_id" label="商品ID" width="90" />
        <el-table-column prop="product_name" label="商品" min-width="180" show-overflow-tooltip />
        <el-table-column prop="product_category" label="分类" width="140" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.product_category_name || row.product_category || '—' }}
          </template>
        </el-table-column>
        <el-table-column prop="on_hand" label="现有" width="100" />
        <el-table-column prop="reserved" label="预占" width="100" />
        <el-table-column label="可用" width="110">
          <template #default="{ row }">
            <el-tag :type="(Number(row.on_hand) - Number(row.reserved)) > 0 ? 'success' : 'danger'" effect="light">
              {{ Number(row.on_hand) - Number(row.reserved) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" type="success" :disabled="!canAdjust" @click="openAdjust('in', row)">入库</el-button>
            <el-button
              size="small"
              type="danger"
              :disabled="!canAdjust || (availableByProductId.get(row.product_id) || 0) <= 0"
              @click="openAdjust('out', row)"
            >
              出库
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <el-card class="card">
      <template #header>
        <div class="header">
          <div class="title">库存流水</div>
          <div class="actions">
            <el-button class="btn-refresh" @click="loadFlows">刷新</el-button>
          </div>
        </div>
      </template>
      <el-table :data="flows" stripe v-loading="loadingFlows" class="table">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="类型" width="110">
          <template #default="{ row }">
            <el-tag :type="flowTagType(row.flow_type)" effect="light">{{ flowText(row.flow_type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="product_id" label="商品ID" width="90" />
        <el-table-column prop="quantity" label="数量" width="90" />
        <el-table-column prop="source_order_id" label="来源订单" width="110" />
        <el-table-column prop="remarks" label="备注" min-width="180" show-overflow-tooltip />
        <el-table-column label="时间" width="170">
          <template #default="{ row }">
            {{ dayjs(row.created_at).format('YYYY-MM-DD HH:mm:ss') }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <el-dialog v-model="adjustOpen" title="库存调整" width="560px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="配送点">
          <el-select v-model="adjustForm.delivery_point_id" placeholder="选择配送点" style="width: 100%">
            <el-option v-for="p in points" :key="p.id" :label="`${p.name} (#${p.id})`" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="商品">
          <el-select v-model="adjustForm.product_id" placeholder="选择商品" style="width: 100%">
            <el-option v-for="p in products" :key="p.id" :label="`${p.name} (#${p.id})`" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="adjustForm.type" placeholder="选择类型" style="width: 100%">
            <el-option label="入库" value="in" />
            <el-option label="出库" value="out" />
            <el-option label="调整" value="adjust" />
          </el-select>
        </el-form-item>
        <el-form-item label="数量">
          <el-input-number v-model="adjustForm.quantity" :min="1" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="adjustForm.remarks" placeholder="选填" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="adjustOpen = false">取消</el-button>
        <el-button type="primary" @click="submitAdjust">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<style scoped lang="scss">
.grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}
.card {
  border-radius: 14px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.title {
  font-weight: 800;
}
.actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.table {
  width: 100%;
}
</style>
