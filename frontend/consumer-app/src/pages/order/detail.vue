<template>
  <view class="detail-page" v-if="order">

    <view class="map-hero" v-if="['dispatched', 'in_transit'].includes(order.status)">
      <map
        id="trackingMap"
        class="fs-map"
        :latitude="mapCenter.lat"
        :longitude="mapCenter.lng"
        :scale="mapScale"
        :markers="markers"
        :polyline="polylines"
        :show-location="true"
        :enable-3D="true"
        :show-compass="true"
        style="width: 100%; height: 600rpx;"
      >
        <cover-view class="map-overlay-glass">
          <cover-view class="mo-row">
            <cover-view class="mo-stat">
              <cover-view class="mo-val">{{ tracking?.eta_minutes || 0 }}</cover-view>
              <cover-view class="mo-label">预计分钟</cover-view>
            </cover-view>
            <cover-view class="mo-line"></cover-view>
            <cover-view class="mo-stat">
              <cover-view class="mo-val" :class="tempClass">{{ tracking?.temperature_c?.toFixed(1) || '--' }}°C</cover-view>
              <cover-view class="mo-label">当前温度</cover-view>
            </cover-view>
            <cover-view class="mo-line"></cover-view>
            <cover-view class="mo-stat">
              <cover-view class="mo-val">{{ tracking?.drone?.altitude_m?.toFixed(0) || '--' }}m</cover-view>
              <cover-view class="mo-label">飞行高度</cover-view>
            </cover-view>
          </cover-view>
          <cover-view class="mo-status-bar">
             <cover-view class="mo-status-dot" :class="{ 'blink': true }"></cover-view>
             <cover-view class="mo-status-text">无人机实时配送中...</cover-view>
          </cover-view>
        </cover-view>
      </map>
    </view>

    <view class="status-hero" :class="'h-' + order.status" v-else>
      <view class="hero-bg-glow"></view>
      <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>
      
      <view class="status-content">
        <text class="s-emoji">{{ statusEmoji(order.status) }}</text>
        <text class="s-title">{{ statusText(order.status) }}</text>
        <view v-if="order.status === 'created' && countdown > 0" class="countdown-glass">
          <text class="c-lab">请于 {{ formatCountdown(countdown) }} 内完成支付</text>
        </view>
        <text class="s-desc" v-else>{{ statusDesc(order.status) }}</text>
      </view>

      <view class="flight-node-wrap" v-if="order.status === 'delivered'">
        <view class="node-line"></view>
        <view class="node drone-node">
          <text>🚁</text>
        </view>
        <view class="node home-node done">
          <text>🏠</text>
        </view>
      </view>
    </view>

    <view class="content-cards">
      <!-- Address Section -->
      <view class="glass-card address-card">
        <view class="a-icon">📍</view>
        <view class="a-info">
          <view class="a-top">
            <text class="a-name">{{ order.ship_name }}</text>
            <text class="a-phone">{{ order.ship_phone }}</text>
          </view>
          <text class="a-detail">{{ order.ship_city }}{{ order.ship_district }}{{ order.ship_detail }}</text>
        </view>
      </view>

      <!-- Items List -->
      <view class="glass-card items-card">
        <view class="c-head">
          <text class="c-title">配送清单</text>
          <text class="c-count">共 {{ order.items.length }} 种商品</text>
        </view>
        <view class="p-list">
          <view v-for="item in order.items" :key="item.id" class="p-row">
            <image :src="item.image_url || '/static/placeholder.png'" class="p-img" mode="aspectFill" />
            <view class="p-info">
              <text class="p-name">{{ item.name }}</text>
              <view class="p-sub-row">
                <text class="p-price">¥{{ item.unit_price.toFixed(2) }}</text>
                <text class="p-qty">x {{ item.quantity }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Professional Bill -->
      <view class="glass-card bill-card">
        <view class="bill-row">
          <text class="b-lab">订单编号</text>
          <text class="b-val mono">{{ order.order_no }}</text>
        </view>
        <view class="bill-row">
          <text class="b-lab">下单时间</text>
          <text class="b-val">{{ formatDate(order.created_at) }}</text>
        </view>
        <view class="h-divider"></view>
        <view class="bill-row">
          <text class="b-lab">商品合计</text>
          <text class="b-val">¥{{ (order.total_price - (order.delivery_fee || 0)).toFixed(2) }}</text>
        </view>
        <view class="bill-row">
          <text class="b-lab">冷链物流</text>
          <text class="b-val green">¥{{ (order.delivery_fee || 0).toFixed(2) }}</text>
        </view>
        <view class="bill-total">
          <text class="t-lab">实付款</text>
          <view class="t-val">
            <text class="t-sym">¥</text>
            <text class="t-num">{{ order.total_price.toFixed(2) }}</text>
          </view>
        </view>
      </view>

      <view class="order-notice">
        <text>安全提示：无人机降落请保持3米以外距离</text>
      </view>
      
      <view class="bottom-spacer"></view>
    </view>

    <!-- Bottom Actions -->
    <view class="bottom-floating-actions" v-if="hasActions">
      <view class="action-btn primary" v-if="order.status === 'created'" @tap="payOrder" :loading="paying">
        <text>立即安全支付</text>
        <view class="btn-shimmer"></view>
      </view>
      <view class="action-btn outline" v-if="order.status === 'dispatched'" @tap="goTracking">
        <text>追踪飞行位置</text>
      </view>
      <view class="action-btn success" v-if="order.status === 'delivered'" @tap="confirmReceipt">
        <text>确认取出货物</text>
      </view>
    </view>
  </view>

  <!-- Loading Skeleton -->
  <view class="skeleton-page" v-else>
    <view class="sk-head"></view>
    <view class="sk-card"></view>
    <view class="sk-card"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const order = ref<any>(null)
const tracking = ref<any>(null)
const orderId = ref(0)
const paying = ref(false)
const countdown = ref(0)
const statusBarHeight = ref(44)
let timer: any = null
let trackingTimer: any = null

// Map Refs
const mapScale = ref(16)
const mapCenter = ref({ lat: 39.909, lng: 116.397 })
const markers = ref<any[]>([])
const polylines = ref<any[]>([])

const statusMap: Record<string, string> = {
  created: '待付款', paid: '云端备货', dispatched: '无人机飞行中', in_transit: '无人机飞行中',
  delivered: '已送达', confirmed: '交易完成', cancelled: '已关闭',
}
const emojiMap: Record<string, string> = {
  created: '💸', paid: '📦', dispatched: '🚁', in_transit: '🚁',
  delivered: '🏠', confirmed: '🎉', cancelled: '⌛',
}
const descMap: Record<string, string> = {
  created: '请尽快完成支付以锁定配送时段',
  paid: '商品正在进行航路规划与冷链装箱',
  dispatched: '无人机正在飞往您的配送位点',
  in_transit: '无人机正在飞往您的配送位点',
  delivered: '货物已降落至您的私有仓位，请取件',
  confirmed: '感谢使用低空冷链，期待再次为您服务',
  cancelled: '订单已关闭',
}

function statusText(s: string) { return statusMap[s] || s }
function statusEmoji(s: string) { return emojiMap[s] || '📦' }
function statusDesc(s: string) { return descMap[s] || '' }

const hasActions = computed(() => {
  return order.value && ['created', 'dispatched', 'in_transit', 'delivered'].includes(order.value.status)
})

const tempClass = computed(() => {
  if (!tracking.value || !tracking.value.temperature_c) return ''
  // Hypothermical check logic could go here, for now just simple green
  return 'green' 
})

onLoad((query: any) => {
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
  orderId.value = Number(query?.id || 0)
  loadOrder()
})

onUnmounted(() => { 
  if (timer) clearInterval(timer)
  if (trackingTimer) clearInterval(trackingTimer)
})

async function loadOrder() {
  try {
    const res: any = await request({ url: `/orders/me/${orderId.value}` })
    order.value = res?.data
    if (order.value.status === 'created') startCountdown()
    
    // Start tracking if dispatched
    if (['dispatched', 'in_transit'].includes(order.value.status)) {
      startTracking()
    }
  } catch {}
}

function startTracking() {
  fetchTracking()
  if (!trackingTimer) {
    trackingTimer = setInterval(fetchTracking, 4000)
  }
}

async function fetchTracking() {
  try {
    const res: any = await request({ url: `/orders/${orderId.value}/tracking` })
    tracking.value = res.data
    updateMapData()
  } catch (e) {
    console.error('Tracking fetch failed', e)
  }
}

function updateMapData() {
  const t = tracking.value
  if (!t) return

  // 1. Center map on drone
  if (t.drone) {
    mapCenter.value = { lat: t.drone.lat, lng: t.drone.lng }
  }

  // 2. Markers
  const newMarkers = []
  // Destination
  if (t.destination) {
    newMarkers.push({
      id: 1,
      latitude: t.destination.lat,
      longitude: t.destination.lng,
      iconPath: '/static/tab/home-active.png',
      width: 32, height: 32,
      callout: { content: '收货地', padding: 4, borderRadius: 4, display: 'ALWAYS' }
    })
  }
  // Drone
  if (t.drone) {
    newMarkers.push({
      id: 2,
      latitude: t.drone.lat,
      longitude: t.drone.lng,
      iconPath: '/static/tab/cart-active.png', // Using cart as drone placeholder
      width: 32, height: 32,
      anchor: { x: 0.5, y: 0.5 },
      callout: { content: '无人机配送中', padding: 4, borderRadius: 4, display: 'ALWAYS', bgColor: '#3b82f6', color: '#fff' }
    })
  }
  markers.value = newMarkers

  // 3. Polyline
  if (t.route && t.route.length > 0) {
    const points = t.route.map((p: any) => ({ latitude: p.lat, longitude: p.lng }))
    // Add current drone pos to start of remaining route (optional, but good for visual continuity)
    if (t.drone) points.unshift({ latitude: t.drone.lat, longitude: t.drone.lng })
    
    polylines.value = [{
      points,
      color: '#3b82f6',
      width: 4,
      dottedLine: true,
      arrowLine: true
    }]
  }
}

function startCountdown() {
  // Backend returns UTC time without 'Z' suffix — append it so JS parses correctly
  let createdStr = order.value.created_at
  if (createdStr && !createdStr.endsWith('Z') && !createdStr.includes('+')) {
    createdStr += 'Z'
  }
  const created = new Date(createdStr).getTime()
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
    uni.showToast({ title: '支付成功', icon: 'success' })
    if (timer) clearInterval(timer)
    await loadOrder()
  } catch {} finally {
    paying.value = false
  }
}

async function confirmReceipt() {
  uni.showModal({
    title: '确认取货', content: '确认已从无人机降落仓安全取出货物？',
    success: async (r) => {
      if (r.confirm) {
        await request({ url: `/orders/${orderId.value}/confirm`, method: 'POST' })
        uni.showToast({ title: '确认成功', icon: 'success' })
        loadOrder()
      }
    },
  })
}

function goTracking() { 
  // Should ideally scroll to map or just refresh
  fetchTracking()
}

function formatDate(d: string) { return d ? d.substring(0, 16).replace('T', ' ') : '' }
</script>

<style scoped>
.detail-page { min-height: 100vh; background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%); }

/* MAP HERO */
.map-hero {
  position: relative;
  height: 600rpx;
  width: 100%;
}
.fs-map { width: 100%; height: 100%; }

.map-overlay-glass {
  position: absolute;
  top: 40rpx; left: 32rpx; right: 32rpx;
  background: rgba(15, 23, 42, 0.65);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  border-radius: 32rpx;
  border: 1px solid rgba(255,255,255,0.08);
  padding: 24rpx 32rpx;
  color: #fff;
  box-shadow: 0 8rpx 32rpx rgba(0,0,0,0.25);
  position: relative; overflow: hidden;
}
.map-overlay-glass::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 1rpx;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
}

.mo-row {
  display: flex; justify-content: space-between; align-items: center;
}
.mo-stat { text-align: center; flex: 1; }
.mo-val { font-size: 36rpx; font-weight: 800; color: #fff; line-height: 1.2; }
.mo-val.green { color: #10b981; }
.mo-val.red { color: #ef4444; }
.mo-label { font-size: 22rpx; color: rgba(255,255,255,0.6); margin-top: 4rpx; font-weight: 500; }
.mo-line { width: 1px; height: 40rpx; background: rgba(255,255,255,0.1); }

.mo-status-bar {
  margin-top: 20rpx; padding-top: 20rpx;
  border-top: 1px solid rgba(255,255,255,0.1);
  display: flex; align-items: center; gap: 16rpx;
}
.mo-status-dot {
  width: 16rpx; height: 16rpx; background: #3b82f6; border-radius: 50%;
  box-shadow: 0 0 10rpx #3b82f6;
}
.mo-status-dot.blink { animation: pulse 2s infinite; }
.mo-status-text { font-size: 24rpx; color: #3b82f6; font-weight: 600; }

@keyframes pulse {
  0% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.2); }
  100% { opacity: 1; transform: scale(1); }
}

/* Status Hero (Fallback) */
.status-hero {
  position: relative; padding: 0 48rpx 100rpx;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  overflow: hidden;
}
.hero-bg-glow {
  position: absolute; top: -100rpx; right: -100rpx;
  width: 400rpx; height: 400rpx;
  background: radial-gradient(circle, rgba(59, 130, 246, 0.1) 0%, transparent 70%);
}

.status-content { position: relative; z-index: 5; text-align: center; padding-top: 40rpx; }
.s-emoji { font-size: 80rpx; display: block; }
.s-title { font-size: 44rpx; font-weight: 800; color: #fff; margin-top: 20rpx; display: block; }
.s-desc { font-size: 24rpx; color: rgba(255,255,255,0.4); margin-top: 12rpx; display: block; font-weight: 600; }

.countdown-glass {
  display: inline-block; margin-top: 24rpx; padding: 10rpx 30rpx;
  background: rgba(255,255,255,0.05); backdrop-filter: blur(10px);
  border-radius: 40rpx; border: 1px solid rgba(255,255,255,0.1);
}
.c-lab { font-size: 24rpx; color: #fbbf24; font-weight: 700; }

/* Flight Nodes */
.flight-node-wrap {
  position: relative; margin-top: 80rpx; height: 60rpx;
  display: flex; justify-content: space-between; align-items: center; padding: 0 60rpx;
}
.node-line {
  position: absolute; left: 100rpx; right: 100rpx; top: 30rpx;
  height: 0; border-top: 2rpx dashed rgba(255,255,255,0.1);
}
.node {
  width: 60rpx; height: 60rpx; background: rgba(255,255,255,0.05);
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-size: 30rpx; z-index: 2; border: 1px solid rgba(255,255,255,0.1);
}
.drone-node.moving {
  animation: hover 2s infinite ease-in-out;
  background: rgba(59, 130, 246, 0.2); border-color: #3b82f6;
  box-shadow: 0 0 20rpx rgba(59, 130, 246, 0.4);
}
.home-node.done { background: rgba(16, 185, 129, 0.2); border-color: #10b981; }

@keyframes hover {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10rpx); }
}

/* Content Area */
.content-cards {
  margin-top: -60rpx; position: relative; z-index: 10;
  padding: 0 32rpx 200rpx;
}

.glass-card {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 32rpx 40rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  position: relative; overflow: hidden;
}
.glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}

.address-card { display: flex; align-items: center; gap: 24rpx; }
.a-icon { font-size: 40rpx; opacity: 0.8; }
.a-top { display: flex; align-items: baseline; gap: 16rpx; }
.a-name { font-size: 32rpx; font-weight: 800; color: #1e293b; }
.a-phone { font-size: 24rpx; color: #94a3b8; font-weight: 600; }
.a-detail { font-size: 26rpx; color: #64748b; margin-top: 8rpx; display: block; line-height: 1.5; font-weight: 500; }

.c-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30rpx; }
.c-title { font-size: 28rpx; font-weight: 800; color: #1e293b; }
.c-count { font-size: 22rpx; color: #94a3b8; font-weight: 700; }

.p-row { display: flex; align-items: center; gap: 24rpx; margin-bottom: 24rpx; }
.p-img { width: 100rpx; height: 100rpx; border-radius: 20rpx; background: #f8fafc; flex-shrink: 0; }
.p-info { flex: 1; }
.p-name { font-size: 28rpx; font-weight: 700; color: #334155; display: block; }
.p-sub-row { display: flex; justify-content: space-between; margin-top: 12rpx; }
.p-price { font-size: 26rpx; font-weight: 800; color: #1e293b; }
.p-qty { font-size: 24rpx; color: #94a3b8; font-weight: 600; }

.bill-card .bill-row { display: flex; justify-content: space-between; margin-bottom: 24rpx; }
.b-lab { font-size: 26rpx; color: #94a3b8; font-weight: 600; }
.b-val { font-size: 26rpx; color: #1e293b; font-weight: 700; }
.b-val.mono { font-family: monospace; opacity: 0.7; }
.b-val.green { color: #10b981; }

.h-divider { height: 1px; background: rgba(0,0,0,0.03); margin: 20rpx 0 30rpx; }

.bill-total { display: flex; justify-content: flex-end; align-items: baseline; gap: 20rpx; }
.t-lab { font-size: 24rpx; color: #1e293b; font-weight: 800; }
.t-sym { font-size: 24rpx; color: #1e293b; font-weight: 900; }
.t-num { font-size: 44rpx; color: #1e293b; font-weight: 900; }

.order-notice { text-align: center; margin-top: 40rpx; opacity: 0.4; }
.order-notice text { font-size: 20rpx; color: #64748b; font-weight: 600; }

/* Bottom Action */
.bottom-floating-actions {
  position: fixed; bottom: 60rpx; left: 40rpx; right: 40rpx; z-index: 100;
}
.action-btn {
  height: 100rpx; border-radius: 50rpx; display: flex; align-items: center; justify-content: center;
  font-size: 30rpx; font-weight: 800; box-shadow: 0 20rpx 40rpx rgba(100,120,160,0.1);
  position: relative; overflow: hidden; transition: all 0.2s;
}
.action-btn:active { transform: scale(0.97); box-shadow: 0 0 40rpx rgba(120, 180, 255, 0.4); }
.action-btn.primary { background: linear-gradient(135deg, #3b82f6 0%, #2563eb 50%, #6366f1 100%); color: #fff; }
.action-btn.success { background: linear-gradient(135deg, #10b981, #059669); color: #fff; }
.action-btn.outline {
  background: rgba(255,255,255,0.55); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  color: #1e293b; border: 1px solid rgba(255,255,255,0.5);
}

.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,0.15) 50%, transparent 65%);
  animation: shimmer 4s infinite linear;
}
@keyframes shimmer {
  0% { transform: translateX(-150%) skewX(-20deg); }
  100% { transform: translateX(150%) skewX(-20deg); }
}

/* Skeleton */
.skeleton-page { padding: 40rpx 32rpx; background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%); height: 100vh; }
.sk-head { height: 400rpx; background: rgba(226,232,240,0.5); border-radius: 40rpx; margin-bottom: 40rpx; }
.sk-card { height: 200rpx; background: rgba(226,232,240,0.5); border-radius: 40rpx; margin-bottom: 24rpx; }
</style>
