<template>
  <view class="tracking-page page-container">
    <view class="track-status card">
      <view class="flex-between items-center">
        <view>
          <text class="text-lg text-bold">🚁 {{ statusText }}</text>
          <text class="text-sm text-secondary" style="display:block;margin-top:4rpx;">订单号: {{ tracking.order_no || '' }}</text>
        </view>
        <view v-if="tracking.eta_minutes" class="eta-badge">
          <text class="eta-value">{{ tracking.eta_minutes }}</text>
          <text class="eta-label">分钟送达</text>
        </view>
      </view>
    </view>
    <view class="card">
      <text class="text-bold mb-md" style="display:block;">📊 实时数据</text>
      <view class="data-grid">
        <view class="data-item">
          <text class="data-icon">🧊</text>
          <text class="data-value" :class="{ 'text-danger': tempAnomaly }">{{ tracking.temperature_c?.toFixed(1) || '--' }}°C</text>
          <text class="data-label">箱内温度</text>
        </view>
        <view class="data-item">
          <text class="data-icon">💧</text>
          <text class="data-value">{{ tracking.humidity_pct || '--' }}%</text>
          <text class="data-label">箱内湿度</text>
        </view>
        <view class="data-item">
          <text class="data-icon">💨</text>
          <text class="data-value">{{ tracking.speed_mps ? (tracking.speed_mps * 3.6).toFixed(0) : '--' }}</text>
          <text class="data-label">速度 km/h</text>
        </view>
        <view class="data-item">
          <text class="data-icon">📏</text>
          <text class="data-value">{{ tracking.altitude_m?.toFixed(0) || '--' }}</text>
          <text class="data-label">高度 m</text>
        </view>
        <view class="data-item" style="width: 100%; border-top: 1px solid rgba(0,0,0,0.05); padding-top: 20rpx; margin-top: 10rpx;">
          <text class="data-icon">🔋</text>
          <text class="data-value" :class="{ 'text-warning': (tracking.battery_pct || 0) < 20 }">{{ tracking.battery_pct || '--' }}%</text>
          <text class="data-label">电量</text>
        </view>
      </view>
      <view class="temp-bar mt-md" v-if="tracking.temperature_c != null">
        <view class="temp-fill" :style="{ width: tempPercent + '%' }" :class="tempAnomaly ? 'temp-danger' : 'temp-normal'"></view>
        <text class="temp-text text-sm">{{ tempAnomaly ? '⚠️ 温度异常' : '✅ 温度正常' }}</text>
      </view>
    </view>
    <view class="card">
      <text class="text-bold mb-md" style="display:block;">📜 配送时间线</text>
      <view v-for="(event, index) in timeline" :key="index" class="timeline-item">
        <view class="timeline-dot" :class="{ active: index === 0 }"></view>
        <view class="timeline-line" v-if="index < timeline.length - 1"></view>
        <view class="timeline-content">
          <text class="timeline-text">{{ event.text }}</text>
          <text class="text-sm text-secondary">{{ event.time }}</text>
        </view>
      </view>
    </view>
    
    <!-- 签收照片弹窗 -->
    <view class="modal-mask" v-if="showDeliveryModal" @click="showDeliveryModal = false">
      <view class="modal-content" @click.stop>
        <view class="modal-header">
          <text class="text-lg text-bold">🎉 您的冷链包裹已送达</text>
        </view>
        <view class="modal-body">
          <image 
            v-if="tracking.proof_photo_url"
            :src="formatImageUrl(tracking.proof_photo_url)"
            mode="aspectFill"
            class="proof-photo"
          ></image>
          <text class="text-sm text-secondary mt-sm" style="display:block; text-align: center;">配送器已完成现场留资拍照，请及时取货</text>
        </view>
        <view class="modal-footer">
          <button class="btn-primary" @click="showDeliveryModal = false" style="width: 100%; margin-top: 30rpx;">我知道了</button>
        </view>
      </view>
    </view>
    
  </view>
</template>
<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request, formatImageUrl } from '../../utils/request'
const orderId = ref(0)
const tracking = ref<any>({})
let pollTimer: any = null
let wsTask: any = null
const showDeliveryModal = ref(false)

const statusText = computed(() => {
  if (tracking.value.status === 'dispatched') return '正在配送中'
  if (tracking.value.status === 'delivered') return '已送达'
  return '准备中'
})
const tempAnomaly = computed(() => {
  const t = tracking.value.temperature_c
  if (t == null) return false
  return t > 10 || t < -25
})
const tempPercent = computed(() => {
  const t = tracking.value.temperature_c || 0
  return Math.min(100, Math.max(0, ((t + 25) / 40) * 100))
})
const timeline = computed(() => {
  const events: any[] = []
  const d = tracking.value
  if (d.created_at) events.push({ text: '✅ 订单已创建', time: formatTime(d.created_at) })
  if (d.paid_at) events.push({ text: '✅ 订单已支付', time: formatTime(d.paid_at) })
  if (d.dispatched_at) events.push({ text: '✅ 无人机已起飞', time: formatTime(d.dispatched_at) })
  if (d.status === 'dispatched') events.push({ text: '🔄 正在配送中...', time: '进行中' })
  if (d.delivered_at) events.push({ text: '✅ 已送达', time: formatTime(d.delivered_at) })
  if (d.eta_minutes && d.status === 'dispatched') {
    events.push({ text: `⬜ 预计 ${d.eta_minutes} 分钟后送达`, time: '' })
  }
  return events.reverse()
})
function connectWebSocket() {
  let host = 'localhost:8000'
  if (typeof window !== 'undefined' && window.location && window.location.host) {
    if (!window.location.host.includes(':5173') && !window.location.host.includes(':8080')) {
      host = window.location.host
    }
  }
  const protocol = (typeof window !== 'undefined' && window.location.protocol === 'https:') ? 'wss:' : 'ws:'
  const wsUrl = `${protocol}//${host}/ws/orders/${orderId.value}`
  
  wsTask = uni.connectSocket({
    url: wsUrl,
    success: () => console.log('WS connected to tracking')
  })
  
  const onMsg = (res: any) => {
    try {
      const msg = JSON.parse(res.data)
      if (msg.type === 'tracking_update') {
        const telemetry = msg.telemetry
        if (tracking.value) {
            tracking.value.temperature_c = telemetry.temperature_c
            tracking.value.humidity_pct = telemetry.humidity_pct
            tracking.value.speed_mps = telemetry.speed_mps
            tracking.value.altitude_m = telemetry.altitude_m
            tracking.value.battery_pct = telemetry.battery_pct
        }
      } else if (msg.type === 'status_update') {
        if (tracking.value) tracking.value.status = msg.status
        if (msg.status === 'delivered') {
          if (tracking.value) tracking.value.proof_photo_url = msg.proof_photo_url
          showDeliveryModal.value = true
          uni.vibrateLong && uni.vibrateLong({ success: () => {} })
        }
      }
    } catch(e) {}
  }

  if (wsTask && wsTask.onMessage) {
    wsTask.onMessage(onMsg)
  } else {
    uni.onSocketMessage(onMsg)
  }
}

onLoad((query: any) => {
  orderId.value = Number(query?.id || 0)
  loadTracking()
  pollTimer = setInterval(loadTracking, 3000)
  connectWebSocket()
})
onUnmounted(() => { 
  if (pollTimer) clearInterval(pollTimer) 
  if (wsTask && wsTask.close) wsTask.close()
  else if (wsTask) uni.closeSocket()
})
async function loadTracking() {
  try {
    const res: any = await request({ url: `/orders/${orderId.value}/tracking`, showError: false })
    if (res?.data) tracking.value = res.data
  } catch {}
}
function formatTime(d: string) { return d ? d.substring(11, 16) : '' }
</script>
<style scoped>
.tracking-page {
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
}
.eta-badge {
  display: flex; flex-direction: column; align-items: center;
  background: rgba(59, 130, 246, 0.75); color: #fff;
  padding: 12rpx 24rpx; border-radius: 40rpx;
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255,255,255,0.3);
  box-shadow: 0 8rpx 20rpx rgba(59, 130, 246, 0.2);
}
.eta-value { font-size: 36rpx; font-weight: 700; line-height: 1; }
.eta-label { font-size: 18rpx; margin-top: 4rpx; }
.data-grid { display: flex; flex-wrap: wrap; }
.data-item {
  width: 50%; display: flex; flex-direction: column;
  align-items: center; padding: 16rpx 0;
}
.data-icon { font-size: 32rpx; margin-bottom: 4rpx; }
.data-value { font-size: 36rpx; font-weight: 700; color: #3b82f6; }
.data-label { font-size: 22rpx; color: #94a3b8; margin-top: 2rpx; }
.temp-bar {
  height: 16rpx;
  background: rgba(241,245,249,0.5);
  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  border-radius: 8rpx;
  position: relative; overflow: hidden;
}
.temp-fill { height: 100%; border-radius: 8rpx; transition: width 0.5s ease; }
.temp-normal { background: linear-gradient(90deg, #52C41A, #73D13D); box-shadow: 0 0 12rpx rgba(82, 196, 26, 0.3); }
.temp-danger { background: linear-gradient(90deg, #FF4D4F, #FF7875); box-shadow: 0 0 12rpx rgba(255, 77, 79, 0.3); }
.temp-text { display: block; margin-top: 6rpx; }
.timeline-item { display: flex; position: relative; padding-left: 40rpx; margin-bottom: 24rpx; }
.timeline-item:last-child { margin-bottom: 0; }
.timeline-dot {
  position: absolute; left: 0; top: 8rpx;
  width: 16rpx; height: 16rpx; border-radius: 50%;
  background: #cbd5e1;
}
.timeline-dot.active { background: #3b82f6; box-shadow: 0 0 12rpx rgba(59, 130, 246, 0.5); }
.timeline-line {
  position: absolute; left: 7rpx; top: 28rpx;
  width: 2rpx; bottom: -24rpx;
  background: rgba(226,232,240,0.6);
}
.timeline-content { flex: 1; }
.timeline-text { font-size: 26rpx; display: block; }
.modal-mask {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.6); z-index: 999;
  display: flex; align-items: center; justify-content: center;
}
.modal-content {
  width: 80%; background: #fff; border-radius: 20rpx; padding: 40rpx; box-sizing: border-box;
}
.modal-header { text-align: center; margin-bottom: 20rpx; }
.proof-photo { width: 100%; height: 300rpx; border-radius: 12rpx; background: #eee; }
.mt-sm { margin-top: 16rpx; }
.btn-primary { background: #3b82f6; color: #fff; border: none; border-radius: 40rpx; padding: 16rpx 0; font-size: 30rpx; }
</style>
