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

const route = useRoute()
const router = useRouter()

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
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.order_status || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}

async function load() {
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
    ElMessage.error(e?.response?.data?.detail || '鍔犺浇璁㈠崟澶辫触')
  } finally {
    loading.value = false
  }
}

async function confirmPayment() {
  if (!order.value) return
  try {
    let currentPaymentId = paymentId.value
    if (!currentPaymentId) {
      const payment = await paymentsApi.initiate(order.value.id, order.value.payment_method)
      currentPaymentId = payment.id
      paymentId.value = payment.id
    }
    await paymentsApi.confirm(currentPaymentId)
    ElMessage.success('鏀粯宸茬‘璁?)
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鏀粯纭澶辫触')
  }
}

async function dispatch() {
  try {
    await ordersApi.dispatch(orderId.value, dispatchPointId.value ?? undefined)
    ElMessage.success('宸叉淳鍗?)
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '娲惧崟澶辫触')
  }
}

async function setStatus(status: string) {
  try {
    await ordersApi.updateStatus(orderId.value, status)
    ElMessage.success('鐘舵€佸凡鏇存柊')
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鏇存柊澶辫触')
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
        <div class="title">璁㈠崟璇︽儏</div>
        <div class="actions">
          <el-button @click="router.back()">杩斿洖</el-button>
          <el-select
            v-if="order?.status === 'created' || order?.status === 'paid'"
            v-model="dispatchPointId"
            placeholder="閫夋嫨閰嶉€佺偣锛堝彲閫夛級"
            style="width: 220px"
            clearable
          >
            <el-option v-for="p in deliveryPoints" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
          <el-button
            v-if="order?.status === 'created' && requiresPrepay"
            type="warning"
            @click="confirmPayment"
          >
            纭鏀粯
          </el-button>
          <el-button
            type="primary"
            :disabled="order?.status !== 'created' && order?.status !== 'paid'"
            @click="dispatch"
          >
            娲惧崟
          </el-button>
          <el-button :disabled="!order" @click="setStatus('delivered')">鏍囪閫佽揪</el-button>
        </div>
      </div>
    </template>

    <el-descriptions v-if="order" :column="2" border>
      <el-descriptions-item label="璁㈠崟鍙?>{{ order.order_no }}</el-descriptions-item>
      <el-descriptions-item label="鐘舵€?>
        <el-tag :type="statusMeta(order.status).type" effect="light">{{ statusMeta(order.status).text }}</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="鎬讳环">{{ order.total_price }}</el-descriptions-item>
      <el-descriptions-item label="閰嶉€佽垂">{{ order.delivery_fee }}</el-descriptions-item>
      <el-descriptions-item label="鍐烽摼">{{ order.cold_chain_type }}</el-descriptions-item>
      <el-descriptions-item label="鏀粯">{{ order.payment_method }}</el-descriptions-item>
      <el-descriptions-item label="鏃犱汉鏈?>{{ order.drone_id ?? '-' }}</el-descriptions-item>
      <el-descriptions-item label="閰嶉€佺偣">{{ order.origin_delivery_point_id ?? '-' }}</el-descriptions-item>
      <el-descriptions-item label="鍒涘缓鏃堕棿">{{ dayjs(order.created_at).format('YYYY-MM-DD HH:mm:ss') }}</el-descriptions-item>
      <el-descriptions-item label="鏀惰揣浜?>{{ order.ship_name }}</el-descriptions-item>
      <el-descriptions-item label="鐢佃瘽">{{ order.ship_phone }}</el-descriptions-item>
      <el-descriptions-item label="鍦板潃" :span="2">
        {{ order.ship_city }}{{ order.ship_district }}{{ order.ship_detail }}
      </el-descriptions-item>
    </el-descriptions>

    <div class="split" />

    <el-card shadow="never" class="sub">
      <template #header>
        <div class="sub__title">瀹炴椂杩借釜锛堟帴鍙ｈ繑鍥炲師鏍峰睍绀猴級</div>
      </template>
      <pre class="json">{{ tracking ? JSON.stringify(tracking, null, 2) : '鏆傛棤' }}</pre>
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

