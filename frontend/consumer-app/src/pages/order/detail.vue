<template>
  <view class="detail-page page-container" v-if="order">
    <!-- Status Header -->
    <view class="status-header" :class="'header-' + order.status">
      <text class="status-emoji">{{ statusEmoji(order.status) }}</text>
      <text class="status-title">{{ statusText(order.status) }}</text>
      <!-- Payment Countdown -->
      <view v-if="order.status === 'created' && countdown > 0" class="countdown-row">
        <text class="countdown-text" :class="{ pulse: countdown < 300 }">
          ⏱ 剩余支付时间 {{ formatCountdown(countdown) }}
        </text>
      </view>
    </view>

    <!-- Address -->
    <view class="card">
      <view class="flex-between">
        <text class="text-bold">{{ order.ship_name }}</text>
        <text class="text-sm text-secondary">{{ order.ship_phone }}</text>
      </view>
      <text class="text-sm text-secondary mt-sm">{{ order.ship_city }} {{ order.ship_district }} {{ order.ship_detail }}</text>
    </view>

    <!-- Items -->
    <view class="card">
      <view v-for="item in order.items" :key="item.id" class="item-row">
        <image :src="item.image_url || '/static/placeholder.png'" class="item-img" mode="aspectFill" />
        <view class="item-info">
          <text class="text-ellipsis">{{ item.name }}</text>
          <view class="flex-between mt-sm">
            <text class="price-sm">{{ item.unit_price.toFixed(2) }}</text>
            <text class="text-sm text-secondary">×{{ item.quantity }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Price Summary -->
    <view class="card">
      <view class="summary-row"><text>订单编号</text><text class="text-sm text-secondary">{{ order.order_no }}</text></view>
      <view class="summary-row"><text>下单时间</text><text class="text-sm text-secondary">{{ formatDate(order.created_at) }}</text></view>
      <view class="divider" style="margin:12rpx 0;"></view>
      <view class="summary-row"><text>商品总额</text><text>¥{{ (order.total_price - (order.delivery_fee || 0) + (order.discount_amount || 0)).toFixed(2) }}</text></view>
      <view class="summary-row"><text>运费</text><text>¥{{ (order.delivery_fee || 0).toFixed(2) }}</text></view>
      <view class="summary-row" v-if="order.discount_amount"><text>优惠</text><text class="text-danger">-¥{{ order.discount_amount.toFixed(2) }}</text></view>
      <view class="divider" style="margin:12rpx 0;"></view>
      <view class="summary-row total-row">
        <text class="text-bold">实付金额</text>
        <text class="price" style="font-size:40rpx;">{{ order.total_price.toFixed(2) }}</text>
      </view>
    </view>

    <!-- Actions -->
    <view style="height:140rpx;"></view>
    <view class="bottom-bar" v-if="order.status === 'created' || order.status === 'dispatched' || order.status === 'delivered'">
      <view class="flex-1"></view>
      <button v-if="order.status === 'created'" class="btn btn-primary" @tap="payOrder" :loading="paying">
        💳 确认支付 ¥{{ order.total_price.toFixed(2) }}
      </button>
      <button v-if="order.status === 'dispatched'" class="btn btn-primary" @tap="goTracking">
        🚁 查看物流
      </button>
      <button v-if="order.status === 'delivered'" class="btn btn-primary" @tap="confirmReceipt">
        ✅ 确认收货
      </button>
    </view>
  </view>
  <!-- Skeleton -->
  <view class="page-container" v-else>
    <view class="skeleton" style="width:100%;height:120rpx;margin-bottom:24rpx;border-radius:16rpx;"></view>
    <view class="skeleton" style="width:100%;height:200rpx;margin-bottom:24rpx;border-radius:16rpx;"></view>
    <view class="skeleton" style="width:100%;height:300rpx;border-radius:16rpx;"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const order = ref<any>(null)
const orderId = ref(0)
const showPay = ref(false)
const paying = ref(false)
const countdown = ref(0)
let timer: any = null

const statusMap: Record<string, string> = {
  created: '待付款', paid: '已支付', dispatched: '配送中',
  delivered: '已送达', confirmed: '已完成', cancelled: '已取消',
}
const emojiMap: Record<string, string> = {
  created: '💰', paid: '📋', dispatched: '🚁',
  delivered: '📦', confirmed: '✅', cancelled: '❌',
}

function statusText(s: string) { return statusMap[s] || s }
function statusEmoji(s: string) { return emojiMap[s] || '📦' }

onLoad((query: any) => {
  orderId.value = Number(query?.id || 0)
  if (query?.pay === '1') showPay.value = true
  loadOrder()
})

onUnmounted(() => { if (timer) clearInterval(timer) })

async function loadOrder() {
  try {
    const res: any = await request({ url: `/orders/mine/${orderId.value}` })
    order.value = res?.data
    startCountdown()
  } catch {}
}

function startCountdown() {
  if (!order.value || order.value.status !== 'created') return
  const created = new Date(order.value.created_at).getTime()
  const deadline = created + 20 * 60 * 1000
  const update = () => {
    const now = Date.now()
    countdown.value = Math.max(0, Math.floor((deadline - now) / 1000))
    if (countdown.value <= 0) {
      clearInterval(timer)
      order.value.status = 'cancelled'
    }
  }
  update()
  timer = setInterval(update, 1000)
}

function formatCountdown(secs: number) {
  const m = Math.floor(secs / 60).toString().padStart(2, '0')
  const s = (secs % 60).toString().padStart(2, '0')
  return `${m}:${s}`
}

async function payOrder() {
  if (paying.value) return
  paying.value = true
  try {
    await request({ url: `/orders/${orderId.value}/pay`, method: 'POST' })
    uni.showToast({ title: '支付成功！', icon: 'success' })
    if (timer) clearInterval(timer)
    await loadOrder()
  } catch {} finally {
    paying.value = false
  }
}

async function confirmReceipt() {
  uni.showModal({
    title: '确认收货', content: '确认已收到商品？',
    success: async (r) => {
      if (r.confirm) {
        await request({ url: `/orders/${orderId.value}/confirm`, method: 'POST' })
        uni.showToast({ title: '已确认收货', icon: 'success' })
        loadOrder()
      }
    },
  })
}

function goTracking() { uni.navigateTo({ url: `/pages/order/tracking?id=${orderId.value}` }) }
function formatDate(d: string) { return d ? d.substring(0, 16).replace('T', ' ') : '' }
</script>

<style scoped>
.detail-page { background: var(--color-bg); }
.status-header {
  margin: -24rpx -24rpx 24rpx -24rpx;
  padding: 40rpx 32rpx;
  border-radius: 0 0 24rpx 24rpx;
  text-align: center;
}
.header-created { background: linear-gradient(135deg, #FAAD14, #FFC53D); }
.header-paid { background: linear-gradient(135deg, #2C3E50, #3D5166); }
.header-dispatched { background: linear-gradient(135deg, #1890FF, #40A9FF); }
.header-delivered { background: linear-gradient(135deg, #52C41A, #73D13D); }
.header-confirmed { background: linear-gradient(135deg, #8C8C8C, #BFBFBF); }
.header-cancelled { background: linear-gradient(135deg, #FF4D4F, #FF7875); }
.status-emoji { font-size: 48rpx; display: block; }
.status-title { font-size: 36rpx; font-weight: 700; color: #FFF; display: block; margin-top: 8rpx; }
.countdown-row { margin-top: 12rpx; }
.countdown-text { font-size: 28rpx; color: #FFF; font-weight: 600; }

.item-row { display: flex; padding: 12rpx 0; border-bottom: 1rpx solid var(--color-divider); }
.item-row:last-child { border-bottom: none; }
.item-img { width: 120rpx; height: 120rpx; border-radius: 12rpx; margin-right: 16rpx; flex-shrink: 0; }
.item-info { flex: 1; }

.summary-row { display: flex; justify-content: space-between; margin-bottom: 8rpx; font-size: 28rpx; }
.total-row { margin-bottom: 0; }
</style>
