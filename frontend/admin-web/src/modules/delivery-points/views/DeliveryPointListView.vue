<script setup lang="ts">
import { computed, onMounted, reactive, ref, nextTick, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'
import { dictsApi } from '@/api/modules/dicts'
import { deliveryPointsApi, type DeliveryPointCreate, type DeliveryPointUpdate } from '@/api/modules/deliveryPoints'
import type { DeliveryPoint, DictOption } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
import { loadAMap } from '@/utils/amap'
const loading = ref(false)
const rows = ref<DeliveryPoint[]>([])
const { can } = usePermissions()
const canManage = computed(() => can('delivery-point:manage'))
const statusOptions = ref<DictOption[]>([])
const statusAllOption = ref<DictOption | null>(null)
const statusMap = computed(() => {
  const map: Record<string, DictOption> = {}
  for (const item of statusOptions.value) {
    map[item.value] = item
  }
  return map
})
const statusFilterOptions = computed(() => {
  return statusAllOption.value ? [statusAllOption.value, ...statusOptions.value] : statusOptions.value
})
const filters = reactive({
  status: '',
})
const dialogOpen = ref(false)
const dialogTitle = ref('新建配送点')
const editingId = ref<number | null>(null)
const form = reactive<DeliveryPointCreate>({
  name: '',
  address: '',
  lat: 0,
  lng: 0,
  capacity: 0,
  temperature_min: 2,
  temperature_max: 8,
  status: 'active',
})
const statusText = (status: string) => statusMap.value[status]?.label ?? status
const statusTag = (status: string) => statusMap.value[status]?.tag ?? 'info'
function resetForm() {
  form.name = ''
  form.address = ''
  form.lat = 0
  form.lng = 0
  form.capacity = 0
  form.temperature_min = 2
  form.temperature_max = 8
  form.status = statusOptions.value[0]?.value || 'active'
}
async function loadDicts() {
  if (!canManage.value) return
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.delivery_point_status || []
    statusAllOption.value = dicts.common_all || null
    if (!filters.status && statusAllOption.value) {
      filters.status = statusAllOption.value.value
    }
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}
async function load() {
  if (!canManage.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    const status =
      statusAllOption.value && filters.status === statusAllOption.value.value ? undefined : filters.status || undefined
    rows.value = await deliveryPointsApi.list({ status, limit: 500, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载配送点失败')
  } finally {
    loading.value = false
  }
}
function openCreate() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有配送点维护权限')
    return
  }
  resetForm()
  editingId.value = null
  dialogTitle.value = '新建配送点'
  dialogOpen.value = true
  nextTick(() => initAutocomplete())
}
function openEdit(row: DeliveryPoint) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有配送点维护权限')
    return
  }
  editingId.value = row.id
  dialogTitle.value = `编辑：${row.name}`
  form.name = row.name
  form.address = row.address
  form.lat = row.lat
  form.lng = row.lng
  form.capacity = row.capacity
  form.temperature_min = row.temperature_min
  form.temperature_max = row.temperature_max
  form.status = row.status
  dialogOpen.value = true
  nextTick(() => initAutocomplete())
}
async function submit() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有配送点维护权限')
    return
  }
  if (!form.name.trim()) {
    ElMessage.warning('请输入名称')
    return
  }
  if (!form.address.trim()) {
    ElMessage.warning('请输入地址')
    return
  }
  const payload: DeliveryPointUpdate = {
    name: form.name.trim(),
    address: form.address.trim(),
    lat: Number(form.lat),
    lng: Number(form.lng),
    capacity: Number(form.capacity),
    temperature_min: Number(form.temperature_min),
    temperature_max: Number(form.temperature_max),
    status: form.status,
  }
  try {
    if (editingId.value) {
      await deliveryPointsApi.update(editingId.value, payload)
      ElMessage.success('已更新')
    } else {
      await deliveryPointsApi.create(payload as DeliveryPointCreate)
      ElMessage.success('已创建')
    }
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}
const autocompleteRef = ref<any>(null)
async function initAutocomplete() {
  try {
    const AMap = await loadAMap()
    const inputId = 'delivery-point-address-input'
    if (autocompleteRef.value) {
      autocompleteRef.value.off('select')
    }
    const autoOptions = {
      input: inputId,
    }
    const auto = new AMap.AutoComplete(autoOptions)
    autocompleteRef.value = auto
    auto.on('select', (e: any) => {
      const { poi } = e
      if (poi && poi.location) {
        // AMap 2.0 LngLat object has getLng() and getLat()
        form.lng = typeof poi.location.getLng === 'function' ? poi.location.getLng() : poi.location.lng
        form.lat = typeof poi.location.getLat === 'function' ? poi.location.getLat() : poi.location.lat
        form.address = poi.name || poi.address || form.address
      }
    })
  } catch (e) {
    console.error('AMap autocomplete init failed', e)
  }
}
onUnmounted(() => {
  if (autocompleteRef.value) {
    autocompleteRef.value.off('select')
  }
})
onMounted(async () => {
  await loadDicts()
  await load()
})
</script>
<template>
  <div class="page-container">
    <el-card class="card">
      <template #header>
        <div class="header">
          <div class="title">配送点管理</div>
          <div class="actions">
            <el-select v-model="filters.status" placeholder="状态筛选" style="width: 180px" @change="load">
              <el-option v-for="s in statusFilterOptions" :key="s.value" :label="s.label" :value="s.value" />
            </el-select>
          <el-button class="btn-refresh" @click="load">刷新</el-button>
          <el-button class="btn-new" :disabled="!canManage" @click="openCreate">新建</el-button>
        </div>
      </div>
    </template>
      <el-table :data="rows" v-loading="loading" stripe class="table">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="名称" width="160" />
        <el-table-column prop="address" label="地址" min-width="220" show-overflow-tooltip />
        <el-table-column label="温控范围" width="160">
          <template #default="{ row }">
            {{ row.temperature_min }} ~ {{ row.temperature_max }}℃
          </template>
        </el-table-column>
        <el-table-column prop="capacity" label="容量" width="110" />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="statusTag(row.status) as any" effect="light">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="180">
          <template #default="{ row }">
            {{ dayjs(row.updated_at).format('YYYY-MM-DD HH:mm:ss') }}
          </template>
        </el-table-column>
      <el-table-column label="操作" width="140" fixed="right" align="center">
        <template #default="{ row }">
          <el-button size="small" type="primary" :disabled="!canManage" @click="openEdit(row)">编辑</el-button>
        </template>
      </el-table-column>
      </el-table>
    </el-card>
    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="640px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例如：浦东冷链仓" />
        </el-form-item>
        <el-form-item label="地址">
          <el-input id="delivery-point-address-input" v-model="form.address" placeholder="输入地址并从建议列表中选择" />
        </el-form-item>
        <el-form-item label="坐标">
          <div class="grid-2">
            <el-input-number v-model="form.lat" :precision="6" controls-position="right" placeholder="纬度" />
            <el-input-number v-model="form.lng" :precision="6" controls-position="right" placeholder="经度" />
          </div>
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="form.capacity" :min="0" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item label="温控范围">
          <div class="grid-2">
            <el-input-number v-model="form.temperature_min" :precision="1" controls-position="right" placeholder="最低温度" />
            <el-input-number v-model="form.temperature_max" :precision="1" controls-position="right" placeholder="最高温度" />
          </div>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" placeholder="选择状态" style="width: 100%">
            <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
        </el-form-item>
        <div class="hint">坐标用于地图调度与配送范围计算。</div>
      </el-form>
      <template #footer>
        <el-button @click="dialogOpen = false">取消</el-button>
        <el-button type="primary" @click="submit">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>
<style scoped lang="scss">
.page-container {
  display: flex;
  flex-direction: column;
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
.grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  width: 100%;
}
.hint {
  margin-left: 90px;
  color: var(--text-muted);
  font-size: 12px;
}
</style>
<style>
/* Global style to fix AMap Autocomplete dropdown z-index in dialog */
.amap-sug-result {
  z-index: 9999 !important;
}
</style>
