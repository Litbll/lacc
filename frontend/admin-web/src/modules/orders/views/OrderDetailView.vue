<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import dayjs from 'dayjs'

import { dictsApi } from '@/api/modules/dicts'
import { deliveryPointsApi } from '@/api/modules/deliveryPoints'
import { ordersApi } from '@/api/modules/orders'
import { paymentsApi } from '@/api/modules/payments'
import type { DictOption, OrderDetail } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const route = useRoute()
const router = useRouter()
const { can } = usePermissions()
const canRead = computed(() => can('order:read'))
const canDispatch = computed(() => can('order:dispatch'))
const canStatus = computed(() => can('order:status'))
const canFinance = computed(() => can('finance:manage'))

const loading = ref(false)
const order = ref<OrderDetail | null>(null)
const tracking = ref<any>(null)
const deliveryPoints = ref<Array<{ id: number; name: string }>>([])
const dispatchPointId = ref<number | null>(null)
const paymentId = ref<number | null>(null)

const statusOptions = ref<DictOption[]>([])
const statusMap = computed(() => {
  const map: Record<string, DictOption> = {}
  for (const item of statusOptions.value) {
    if (item.value) map[item.value] = item
  }
  return map
})

const orderId = computed(() => Number(route.params.id))
const requiresPrepay = computed(() => {
  const method = order.value?.payment_method
  return method ? !['cod', 'cash', 'offline'].includes(method) : true
})

function statusMeta(status: string): { text: string; type: 'success' | 'warning' | 'info' | 'danger' } {
  const meta = statusMap.value[status]
  if (meta) {
    return { text: meta.label, type: (meta.tag as any) || 'info' }
  }
  return { text: status, type: 'info' }
}

async function loadDicts() {
  if (!canRead.value) return
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.order_status || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}

async function load() {
  if (!canRead.value) {
    order.value = null
    tracking.value = null
    return
  }
  loading.value = true
  try {
    order.value = await ordersApi.get(orderId.value)
    tracking.value = await ordersApi.getTracking(orderId.value)
    const payment = await paymentsApi.getByOrder(orderId.value)
    paymentId.value = payment?.id ?? null
    deliveryPoints.value = (await deliveryPointsApi.list({ limit: 500, offset: 0 })).map((p) => ({
      id: p.id,
      name: p.name,
    }))
    dispatchPointId.value = order.value?.origin_delivery_point_id ?? dispatchPointId.value
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载订单失败')
  } finally {
    loading.value = false
  }
}

async function confirmPayment() {
  if (!canFinance.value) {
    ElMessage.warning('当前账号没有财务处理权限')
    return
  }
  if (!order.value) return
  try {
    let currentPaymentId = paymentId.value
    if (!currentPaymentId) {
      const payment = await paymentsApi.initiate(order.value.id, order.value.payment_method)
      currentPaymentId = payment.id
      paymentId.value = payment.id
    }
    await paymentsApi.confirm(currentPaymentId)
    ElMessage.success('支付已确认')
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '支付确认失败')
  }
}

async function dispatch() {
  if (!canDispatch.value) {
    ElMessage.warning('当前账号没有派单权限')
    return
  }
  try {
    await ordersApi.dispatch(orderId.value, dispatchPointId.value ?? undefined)
    ElMessage.success('已派单')
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '派单失败')
  }
}

async function setStatus(status: string) {
  if (!canStatus.value) {
    ElMessage.warning('当前账号没有更新状态权限')
    return
  }
  try {
    await ordersApi.updateStatus(orderId.value, status)
    ElMessage.success('状态已更新')
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '更新失败')
  }
}

onMounted(() => {
  loadDicts()
  load()
})
</script>

<template>
  <el-card class="card" v-loading="loading">
    <template #header>
      <div class="header">
        <div class="title">订单详情</div>
        <div class="actions">
          <el-button @click="router.back()">返回</el-button>
          <el-select
            v-if="canDispatch && (order?.status === 'created' || order?.status === 'paid')"
            v-model="dispatchPointId"
            placeholder="选择配送点（可选）"
            style="width: 220px"
            clearable
          >
            <el-option v-for="p in deliveryPoints" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
          <el-button
            v-if="order?.status === 'created' && requiresPrepay"
            type="warning"
            :disabled="!canFinance"
            @click="confirmPayment"
          >
            确认支付
          </el-button>
          <el-button
            type="primary"
            :disabled="!canDispatch || (order?.status !== 'created' && order?.status !== 'paid')"
            @click="dispatch"
          >
            派单
          </el-button>
          <el-button type="success" :disabled="!canStatus || !order" @click="setStatus('delivered')">标记送达</el-button>
        </div>
      </div>
    </template>

    <el-descriptions v-if="order" :column="2" border>
      <el-descriptions-item label="订单号">{{ order.order_no }}</el-descriptions-item>
      <el-descriptions-item label="状态">
        <el-tag :type="statusMeta(order.status).type" effect="light">{{ statusMeta(order.status).text }}</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="总价">{{ order.total_price }}</el-descriptions-item>
      <el-descriptions-item label="配送费">{{ order.delivery_fee }}</el-descriptions-item>
      <el-descriptions-item label="冷链">{{ order.cold_chain_type }}</el-descriptions-item>
      <el-descriptions-item label="支付方式">{{ order.payment_method }}</el-descriptions-item>
      <el-descriptions-item label="无人机">{{ order.drone_id ?? '-' }}</el-descriptions-item>
      <el-descriptions-item label="配送点">{{ order.origin_delivery_point_id ?? '-' }}</el-descriptions-item>
      <el-descriptions-item label="创建时间">{{ dayjs(order.created_at).format('YYYY-MM-DD HH:mm:ss') }}</el-descriptions-item>
      <el-descriptions-item label="收货人">{{ order.ship_name }}</el-descriptions-item>
      <el-descriptions-item label="电话">{{ order.ship_phone }}</el-descriptions-item>
      <el-descriptions-item label="地址" :span="2">
        {{ order.ship_city }}{{ order.ship_district }}{{ order.ship_detail }}
      </el-descriptions-item>
    </el-descriptions>

    <div class="split" />

    <el-card shadow="never" class="sub">
      <template #header>
        <div class="sub__title">实时追踪（接口返回原样展示）</div>
      </template>
      <pre class="json">{{ tracking ? JSON.stringify(tracking, null, 2) : '暂无' }}</pre>
    </el-card>
  </el-card>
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
  display: inline-flex;
  gap: 8px;
}
.split {
  height: 12px;
}
.sub {
  border-radius: 14px;
}
.sub__title {
  font-weight: 700;
}
.json {
  margin: 0;
  padding: 12px;
  background: #0b1220;
  color: #e2e8f0;
  border-radius: 12px;
  overflow: auto;
  max-height: 420px;
}
</style>

