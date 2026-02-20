<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { dictsApi } from '@/api/modules/dicts'
import { procurementApi } from '@/api/modules/procurement'
import { productsApi } from '@/api/modules/products'
import type {
  DeliveryPointOption,
  DictOption,
  Employee,
  EmployeeOption,
  ProcurementAlert,
  ProcurementCategoryOption,
  ProcurementCategoryRule,
  ProcurementOrder,
  ProcurementReceipt,
  ProcurementRequest,
  Product,
} from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
const { can } = usePermissions()
const activeTab = ref('rules')
const categoryRules = ref<ProcurementCategoryRule[]>([])
const categoryOptions = ref<ProcurementCategoryOption[]>([])
const alerts = ref<ProcurementAlert[]>([])
const requests = ref<ProcurementRequest[]>([])
const orders = ref<ProcurementOrder[]>([])
const receipts = ref<ProcurementReceipt[]>([])
const employees = ref<EmployeeOption[]>([])
const products = ref<Product[]>([])
const deliveryPoints = ref<DeliveryPointOption[]>([])
const alertStatusOptions = ref<DictOption[]>([])
const requestStatusOptions = ref<DictOption[]>([])
const orderStatusOptions = ref<DictOption[]>([])
const receiptStatusOptions = ref<DictOption[]>([])
const loading = reactive({
  rules: false,
  alerts: false,
  requests: false,
  orders: false,
  receipts: false,
})
const filters = reactive({
  alertStatus: '',
  requestStatus: '',
  orderStatus: '',
  receiptStatus: '',
})
const canRuleManage = computed(() => can('procurement:rule:manage'))
const canAlertRead = computed(() => can('procurement:alert:read'))
const canRequestCreate = computed(() => can('procurement:request:create'))
const canRequestApprove = computed(() => can('procurement:request:approve'))
const canOrderManage = computed(() => can('procurement:order:manage'))
const canOrderApprove = computed(() => can('procurement:order:approve'))
const canReceiptVerify = computed(() => can('procurement:receipt:verify'))
const filteredProducts = computed(() => {
  const code = requestForm.category_code
  if (!code) return []
  return products.value.filter((p) => p.category === code)
})
const managerOptions = computed(() =>
  employees.value.map((e) => ({ label: e.display_name || e.username, value: e.id })),
)
const staffOptions = managerOptions
async function loadBase() {
  const employeePromise = canRuleManage.value
    ? procurementApi.listStaffOptions()
    : Promise.resolve([] as EmployeeOption[])
  const deliveryPointsPromise = canOrderManage.value
    ? procurementApi.listDeliveryPoints()
    : Promise.resolve([] as DeliveryPointOption[])
  const categoryOptionsPromise = canRequestCreate.value
    ? procurementApi.listCategoryOptions()
    : Promise.resolve([] as ProcurementCategoryOption[])
  const [dicts, employeeList, productList, pointList] = await Promise.all([
    dictsApi.admin(),
    employeePromise,
    productsApi.list({ limit: 500, offset: 0 }),
    deliveryPointsPromise,
  ])
  const categoryList = await categoryOptionsPromise
  employees.value = employeeList
  products.value = productList
  deliveryPoints.value = pointList
  categoryOptions.value = categoryList
  alertStatusOptions.value = dicts.procurement_alert_status || []
  requestStatusOptions.value = dicts.procurement_request_status || []
  orderStatusOptions.value = dicts.procurement_order_status || []
  receiptStatusOptions.value = dicts.procurement_receipt_status || []
}
async function loadRules() {
  if (!canRuleManage.value) return
  loading.rules = true
  try {
    categoryRules.value = await procurementApi.listCategoryRules()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载门类规则失败')
  } finally {
    loading.rules = false
  }
}
async function loadAlerts() {
  if (!canAlertRead.value) return
  loading.alerts = true
  try {
    alerts.value = await procurementApi.listAlerts(filters.alertStatus || undefined)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载提醒失败')
  } finally {
    loading.alerts = false
  }
}
async function loadRequests() {
  if (!canRequestCreate.value && !canRequestApprove.value) return
  loading.requests = true
  try {
    requests.value = await procurementApi.listRequests(filters.requestStatus || undefined)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载采购申请失败')
  } finally {
    loading.requests = false
  }
}
async function loadOrders() {
  if (!canOrderManage.value && !canOrderApprove.value) return
  loading.orders = true
  try {
    orders.value = await procurementApi.listOrders(filters.orderStatus || undefined)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载采购单失败')
  } finally {
    loading.orders = false
  }
}
async function loadReceipts() {
  if (!canReceiptVerify.value) return
  loading.receipts = true
  try {
    receipts.value = await procurementApi.listReceipts(filters.receiptStatus || undefined)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载入库单失败')
  } finally {
    loading.receipts = false
  }
}
async function refreshAll() {
  await loadRules()
  await loadAlerts()
  await loadRequests()
  await loadOrders()
  await loadReceipts()
}
async function saveRule(row: ProcurementCategoryRule) {
  if (!canRuleManage.value) return
  try {
    await procurementApi.updateCategoryRule(row.code, {
      threshold: Number(row.threshold || 0),
      manager_id: row.manager_id ?? null,
    })
    ElMessage.success('已保存门类规则')
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  }
}
async function saveStaff(row: ProcurementCategoryRule, staffIds: number[]) {
  if (!canRuleManage.value) return
  try {
    await procurementApi.updateCategoryStaff(row.code, { admin_ids: staffIds })
    ElMessage.success('已更新人员配置')
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '更新失败')
  }
}
const alertDialogOpen = ref(false)
const alertTarget = ref<ProcurementAlert | null>(null)
const alertForm = reactive({ quantity: 1, remark: '' })
function openAlertRequest(row: ProcurementAlert) {
  alertTarget.value = row
  alertForm.quantity = Math.max(Number(row.threshold) - Number(row.current_stock), 1)
  alertForm.remark = ''
  alertDialogOpen.value = true
}
async function submitAlertRequest() {
  if (!alertTarget.value) return
  try {
    await procurementApi.requestFromAlert(alertTarget.value.id, {
      quantity: Number(alertForm.quantity),
      remark: alertForm.remark?.trim() || undefined,
    })
    ElMessage.success('已发起采购申请')
    alertDialogOpen.value = false
    await loadAlerts()
    await loadRequests()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '发起失败')
  }
}
async function ackAlert(row: ProcurementAlert) {
  try {
    await procurementApi.acknowledgeAlert(row.id)
    ElMessage.success('已确认提醒')
    await loadAlerts()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}
const requestDialogOpen = ref(false)
const requestForm = reactive({
  category_code: '',
  remark: '',
  items: [{ product_id: 0, quantity: 1 }],
})
function openRequestCreate() {
  requestForm.category_code = categoryOptions.value[0]?.code || ''
  requestForm.remark = ''
  const firstProductId = filteredProducts.value[0]?.id || 0
  requestForm.items = [{ product_id: firstProductId, quantity: 1 }]
  requestDialogOpen.value = true
}
function addRequestItem() {
  const firstProductId = filteredProducts.value[0]?.id || 0
  requestForm.items.push({ product_id: firstProductId, quantity: 1 })
}
function removeRequestItem(index: number) {
  requestForm.items.splice(index, 1)
}
async function submitRequest() {
  if (!requestForm.category_code) {
    ElMessage.warning('请选择采购门类')
    return
  }
  if (!filteredProducts.value.length) {
    ElMessage.warning('当前门类暂无可选商品')
    return
  }
  if (!requestForm.items.length) {
    ElMessage.warning('请至少添加一项商品')
    return
  }
  try {
    await procurementApi.createRequest({
      category_code: requestForm.category_code,
      remark: requestForm.remark?.trim() || undefined,
      items: requestForm.items.map((i) => ({ product_id: i.product_id, quantity: Number(i.quantity) })),
    })
    ElMessage.success('已提交采购申请')
    requestDialogOpen.value = false
    await loadRequests()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}
async function approveRequest(row: ProcurementRequest) {
  try {
    await procurementApi.approveRequest(row.id)
    ElMessage.success('已审批通过')
    await loadRequests()
    await loadOrders()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '审批失败')
  }
}
async function rejectRequest(row: ProcurementRequest) {
  try {
    await procurementApi.rejectRequest(row.id)
    ElMessage.success('已驳回')
    await loadRequests()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '驳回失败')
  }
}
async function approveOrder(row: ProcurementOrder) {
  try {
    await procurementApi.approveOrder(row.id)
    ElMessage.success('已审批采购单')
    await loadOrders()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '审批失败')
  }
}
async function markOrdered(row: ProcurementOrder) {
  try {
    await procurementApi.markOrdered(row.id)
    ElMessage.success('已标记采购中')
    await loadOrders()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}
const receiptDialogOpen = ref(false)
const receiptTarget = ref<ProcurementOrder | null>(null)
const receiptForm = reactive({
  delivery_point_id: null as number | null,
  items: [] as Array<{ product_id: number; product_name: string; expected_qty: number; actual_qty: number }>,
})
function openReceiptCreate(row: ProcurementOrder) {
  receiptTarget.value = row
  receiptForm.delivery_point_id = deliveryPoints.value[0]?.id || null
  receiptForm.items = (row.items || []).map((i) => ({
    product_id: i.product_id,
    product_name: i.product_name,
    expected_qty: i.quantity,
    actual_qty: i.quantity,
  }))
  receiptDialogOpen.value = true
}
async function submitReceipt() {
  if (!receiptTarget.value) return
  try {
    await procurementApi.createReceipt(receiptTarget.value.id, {
      delivery_point_id: receiptForm.delivery_point_id ?? undefined,
      items: receiptForm.items.map((i) => ({ product_id: i.product_id, actual_qty: Number(i.expected_qty) })),
    })
    ElMessage.success('已提交入库单')
    receiptDialogOpen.value = false
    await loadOrders()
    await loadReceipts()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}
async function verifyReceipt(row: ProcurementReceipt, approved: boolean) {
  try {
    await procurementApi.verifyReceipt(row.id, approved)
    ElMessage.success(approved ? '已核验' : '已驳回')
    await loadReceipts()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}
onMounted(async () => {
  try {
    await loadBase()
    await refreshAll()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '初始化失败')
  }
})
watch(
  () => requestForm.category_code,
  (code) => {
    if (!code) return
    const productList = filteredProducts.value
    const fallbackId = productList[0]?.id || 0
    requestForm.items = requestForm.items.map((item) => ({
      ...item,
      product_id: productList.some((p) => p.id === item.product_id) ? item.product_id : fallbackId,
    }))
  },
)
</script>
<template>
  <div class="page">
    <el-card shadow="never" class="card">
      <template #header>
        <div class="header">
          <div class="title">采购管理</div>
          <div class="actions">
            <el-button @click="refreshAll">刷新</el-button>
          </div>
        </div>
      </template>
      <el-tabs v-model="activeTab" class="tabs">
        <el-tab-pane label="门类规则" name="rules">
          <el-table :data="categoryRules" v-loading="loading.rules" stripe>
            <el-table-column prop="name" label="门类" min-width="180" />
            <el-table-column prop="code" label="编码" width="160" />
            <el-table-column label="提醒阈值" width="160">
              <template #default="{ row }">
                <el-input-number v-model="row.threshold" :min="0" controls-position="right" />
              </template>
            </el-table-column>
            <el-table-column label="负责人" min-width="200">
              <template #default="{ row }">
                <el-select v-model="row.manager_id" placeholder="选择负责人" clearable style="width: 180px">
                  <el-option v-for="o in managerOptions" :key="o.value" :label="o.label" :value="o.value" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="负责员工" min-width="240">
              <template #default="{ row }">
                <el-select
                  :model-value="(row.staff || []).map((s: Employee) => s.id)"
                  multiple
                  collapse-tags
                  clearable
                  placeholder="选择员工"
                  style="width: 220px"
                  @change="(val: number[]) => saveStaff(row, val as number[])"
                >
                  <el-option v-for="o in staffOptions" :key="o.value" :label="o.label" :value="o.value" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="130" fixed="right" align="center">
              <template #default="{ row }">
                <el-button type="primary" size="small" :disabled="!canRuleManage" @click="saveRule(row)">保存</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="库存提醒" name="alerts">
          <div class="filter-bar">
            <el-select v-model="filters.alertStatus" placeholder="状态筛选" style="width: 180px" @change="loadAlerts">
              <el-option v-for="o in alertStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
            </el-select>
          </div>
          <el-table :data="alerts" v-loading="loading.alerts" stripe>
            <el-table-column prop="product_name" label="商品" min-width="180" />
            <el-table-column prop="product_category" label="分类" width="120">
              <template #default="{ row }">
                {{ row.product_category_name || row.product_category || '—' }}
              </template>
            </el-table-column>
            <el-table-column prop="current_stock" label="当前库存" width="120" />
            <el-table-column prop="threshold" label="阈值" width="120" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                {{ (alertStatusOptions.find((o) => o.value === row.status) || {}).label || row.status }}
              </template>
            </el-table-column>
            <el-table-column label="负责人" width="160">
              <template #default="{ row }">
                {{ row.manager?.display_name || '—' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="220" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" :disabled="!canAlertRead" @click="ackAlert(row)">确认</el-button>
                <el-button size="small" type="success" :disabled="!canRequestCreate" @click="openAlertRequest(row)">
                  发起采购
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="采购申请" name="requests">
          <div class="filter-bar">
            <el-select v-model="filters.requestStatus" placeholder="状态筛选" style="width: 180px" @change="loadRequests">
              <el-option v-for="o in requestStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
            </el-select>
            <el-button type="primary" :disabled="!canRequestCreate" @click="openRequestCreate">新建申请</el-button>
          </div>
          <el-table :data="requests" v-loading="loading.requests" stripe>
            <el-table-column prop="request_no" label="申请单号" min-width="160" />
            <el-table-column prop="category_code" label="门类" width="120">
              <template #default="{ row }">
                {{ row.category_name || row.category_code || '—' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                {{ (requestStatusOptions.find((o) => o.value === row.status) || {}).label || row.status }}
              </template>
            </el-table-column>
            <el-table-column prop="remark" label="备注" min-width="180" show-overflow-tooltip />
            <el-table-column label="商品明细" min-width="220">
              <template #default="{ row }">
                <div class="inline-items">
                  <span v-for="item in row.items" :key="item.product_id">
                    {{ item.product_name }} × {{ item.quantity }}
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="success" :disabled="!canRequestApprove || row.status !== 'pending'" @click="approveRequest(row)">
                  通过
                </el-button>
                <el-button size="small" type="danger" :disabled="!canRequestApprove || row.status !== 'pending'" @click="rejectRequest(row)">
                  驳回
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="采购单" name="orders">
          <div class="filter-bar">
            <el-select v-model="filters.orderStatus" placeholder="状态筛选" style="width: 180px" @change="loadOrders">
              <el-option v-for="o in orderStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
            </el-select>
          </div>
          <el-table :data="orders" v-loading="loading.orders" stripe>
            <el-table-column prop="order_no" label="采购单号" min-width="160" />
            <el-table-column prop="category_code" label="门类" width="120">
              <template #default="{ row }">
                {{ row.category_name || row.category_code || '—' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                {{ (orderStatusOptions.find((o) => o.value === row.status) || {}).label || row.status }}
              </template>
            </el-table-column>
            <el-table-column label="商品明细" min-width="220">
              <template #default="{ row }">
                <div class="inline-items">
                  <span v-for="item in row.items" :key="item.product_id">
                    {{ item.product_name }} × {{ item.quantity }}
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="240" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="success" :disabled="!canOrderApprove || row.status !== 'pending'" @click="approveOrder(row)">
                  审批
                </el-button>
                <el-button size="small" type="warning" :disabled="!canOrderManage || row.status !== 'approved'" @click="markOrdered(row)">
                  标为采购中
                </el-button>
                <el-button
                  size="small"
                  type="primary"
                  :disabled="!canOrderManage || (row.status !== 'approved' && row.status !== 'ordered')"
                  @click="openReceiptCreate(row)"
                >
                  入库
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="入库单" name="receipts">
          <div class="filter-bar">
            <el-select v-model="filters.receiptStatus" placeholder="状态筛选" style="width: 180px" @change="loadReceipts">
              <el-option v-for="o in receiptStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
            </el-select>
          </div>
          <el-table :data="receipts" v-loading="loading.receipts" stripe>
            <el-table-column prop="order_no" label="采购单号" min-width="160" />
            <el-table-column prop="category_code" label="门类" width="120">
              <template #default="{ row }">
                {{ row.category_name || row.category_code || '—' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                {{ (receiptStatusOptions.find((o) => o.value === row.status) || {}).label || row.status }}
              </template>
            </el-table-column>
            <el-table-column label="明细" min-width="220">
              <template #default="{ row }">
                <div class="inline-items">
                  <span v-for="item in row.items" :key="item.product_id">
                    {{ item.product_name }}（{{ item.actual_qty }}/{{ item.expected_qty }}）
                  </span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="success" :disabled="!canReceiptVerify || row.status !== 'pending'" @click="verifyReceipt(row, true)">
                  验收通过
                </el-button>
                <el-button size="small" type="danger" :disabled="!canReceiptVerify || row.status !== 'pending'" @click="verifyReceipt(row, false)">
                  驳回
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
  <el-dialog v-model="alertDialogOpen" title="发起采购" width="520px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="补货数量">
        <el-input-number v-model="alertForm.quantity" :min="1" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="alertForm.remark" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="alertDialogOpen = false">取消</el-button>
      <el-button type="primary" @click="submitAlertRequest">提交</el-button>
    </template>
  </el-dialog>
  <el-dialog v-model="requestDialogOpen" title="新建采购申请" width="720px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="门类">
        <el-select v-model="requestForm.category_code" placeholder="选择门类" style="width: 100%">
          <el-option v-for="c in categoryOptions" :key="c.code" :label="c.name" :value="c.code" />
        </el-select>
      </el-form-item>
      <el-form-item label="商品明细">
        <div class="request-items">
          <div v-for="(item, idx) in requestForm.items" :key="idx" class="request-item">
            <el-select v-model="item.product_id" placeholder="选择商品" style="width: 280px">
              <el-option v-for="p in filteredProducts" :key="p.id" :label="p.name" :value="p.id" />
            </el-select>
            <el-input-number v-model="item.quantity" :min="1" controls-position="right" />
            <el-button size="small" type="danger" @click="removeRequestItem(idx)">移除</el-button>
          </div>
          <el-button size="small" type="primary" @click="addRequestItem">添加商品</el-button>
        </div>
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="requestForm.remark" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="requestDialogOpen = false">取消</el-button>
      <el-button type="primary" @click="submitRequest">提交</el-button>
    </template>
  </el-dialog>
  <el-dialog v-model="receiptDialogOpen" title="新建入库单" width="720px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="入库站点">
        <el-select v-model="receiptForm.delivery_point_id" placeholder="选择站点" style="width: 100%">
          <el-option v-for="p in deliveryPoints" :key="p.id" :label="p.name" :value="p.id" />
        </el-select>
      </el-form-item>
          <el-form-item label="入库明细">
            <div class="request-items">
              <div v-for="item in receiptForm.items" :key="item.product_id" class="request-item">
                <div class="item-name">{{ item.product_name }}</div>
                <div class="item-expected">应入库：{{ item.expected_qty }}</div>
                <el-input-number v-model="item.actual_qty" :min="0" controls-position="right" disabled />
              </div>
            </div>
          </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="receiptDialogOpen = false">取消</el-button>
      <el-button type="primary" @click="submitReceipt">提交</el-button>
    </template>
  </el-dialog>
</template>
<style scoped lang="scss">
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
}
.filter-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.inline-items {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: rgba(15, 23, 42, 0.75);
}
.request-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
}
.request-item {
  display: flex;
  align-items: center;
  gap: 12px;
}
.item-name {
  min-width: 160px;
  font-weight: 600;
}
.item-expected {
  color: rgba(15, 23, 42, 0.65);
  min-width: 120px;
}
</style>
