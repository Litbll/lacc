<template>
  <view class="tracking-page">
    <view class="bg-layer"></view>
    
    <view class="tk-header">
      <view class="status-hero">
        <view class="sh-icon-wrap" :class="{'pulse': tracking.status === 'dispatched' || tracking.status === 'in_transit'}">
          <text class="sh-emoji">{{ statusEmoji }}</text>
        </view>
        <view class="sh-info">
          <text class="sh-title">{{ statusText }}</text>
          <text class="sh-order">订单号: <text class="mono">{{ tracking.order_no || '--' }}</text></text>
        </view>
      </view>
      <view v-if="tracking.eta_minutes && (tracking.status === 'dispatched' || tracking.status === 'in_transit')" class="eta-box glass">
        <view class="eta-val">
          <text class="en-num">{{ tracking.eta_minutes }}</text>
          <text class="en-unit">min</text>
        </view>
        <text class="eta-lab">预计送达</text>
      </view>
    </view>

    <view class="tk-section">
      <view class="sec-head">
        <text class="sh-icon">📊</text>
        <text class="sh-text">实时飞行数据</text>
      </view>
      
      <view class="data-grid">
        <view class="d-card glass">
          <view class="dc-top">
            <text class="dc-icon">🧊</text>
            <text class="dc-lab">箱内温度</text>
          </view>
          <view class="dc-val" :class="{'text-danger': tempAnomaly}">
            {{ tracking.temperature_c?.toFixed(1) || '--' }}<text class="u">°C</text>
          </view>
        </view>
        <view class="d-card glass">
          <view class="dc-top">
            <text class="dc-icon">💧</text>
            <text class="dc-lab">箱内湿度</text>
          </view>
          <view class="dc-val">
            {{ tracking.humidity_pct || '--' }}<text class="u">%</text>
          </view>
        </view>
        <view class="d-card glass">
          <view class="dc-top">
            <text class="dc-icon">💨</text>
            <text class="dc-lab">飞行速度</text>
          </view>
          <view class="dc-val">
            {{ tracking.speed_mps ? (tracking.speed_mps * 3.6).toFixed(0) : '--' }}<text class="u">km/h</text>
          </view>
        </view>
        <view class="d-card glass">
          <view class="dc-top">
            <text class="dc-icon">📏</text>
            <text class="dc-lab">飞行高度</text>
          </view>
          <view class="dc-val">
            {{ tracking.altitude_m?.toFixed(0) || '--' }}<text class="u">m</text>
          </view>
        </view>
      </view>

      <view class="battery-bar glass mt-4">
        <view class="bb-info">
          <text class="bi-icon">🔋</text>
          <text class="bi-lab">航拍仪与动力电量</text>
        </view>
        <view class="bb-right">
          <view class="bb-track">
            <view class="bb-fill" :style="{ width: (tracking.battery_pct || 0) + '%' }" :class="{ 'warning': (tracking.battery_pct || 0) < 20 }"></view>
          </view>
          <text class="bb-val" :class="{ 'text-danger': (tracking.battery_pct || 0) < 20 }">{{ tracking.battery_pct || '--' }}%</text>
        </view>
      </view>

      <view class="temp-bar glass mt-4" v-if="tracking.temperature_c != null">
        <view class="tb-info">
          <text class="tb-lab">冷链温控状态</text>
          <view class="tb-status" :class="tempAnomaly ? 'danger' : 'safe'">
            <view class="dot"></view>
            <text>{{ tempAnomaly ? '温度异常' : '温度正常' }}</text>
          </view>
        </view>
        <view class="tb-track">
          <view class="tb-fill" :style="{ width: tempPercent + '%' }" :class="tempAnomaly ? 'bg-danger' : 'bg-safe'"></view>
        </view>
      </view>
    </view>

    <view class="tk-section tk-timeline-sec">
      <view class="sec-head">
        <text class="sh-icon">📜</text>
        <text class="sh-text">配送轨迹</text>
      </view>
      <view class="timeline-box glass">
        <view v-for="(event, index) in timeline" :key="index" class="tl-item" :class="{ 'active': event.isActive }">
          <view class="tl-timebox">
            <text class="tt-time">{{ event.time }}</text>
            <text class="tt-date">{{ event.date }}</text>
          </view>
          <view class="tl-mid">
            <view class="tm-dot-wrap">
              <view class="tm-dot"></view>
              <view class="tm-pulse" v-if="event.isActive"></view>
            </view>
            <view class="tm-line" v-if="index < timeline.length - 1"></view>
          </view>
          <view class="tl-content">
            <text class="tc-title">{{ event.title }}</text>
            <text class="tc-desc" v-if="event.desc">{{ event.desc }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 签收照片弹窗 -->
    <view class="modal-mask" v-if="showDeliveryModal" @click="showDeliveryModal = false">
      <view class="modal-content glass" @click.stop>
        <view class="modal-header">
          <text class="mh-title">🎉 您的冷链包裹已送达</text>
        </view>
        <view class="modal-body">
          <image 
            v-if="tracking.proof_photo_url"
            :src="formatImageUrl(tracking.proof_photo_url)"
            mode="aspectFill"
            class="proof-photo"
          ></image>
          <text class="mb-desc">配送器已完成现场留资拍照，请及时取货</text>
        </view>
        <view class="modal-footer">
          <view class="btn-primary" @click="showDeliveryModal = false"><text>我知道了</text></view>
        </view>
      </view>
    </view>
    <view class="bottom-spacer"></view>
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

const emojiMap: Record<string, string> = {
  created: '💸', paid: '📦', dispatched: '🚁', in_transit: '🚁',
  delivered: '🏠', confirmed: '🎉', cancelled: '⌛',
}
const statusEmoji = computed(() => {
  return emojiMap[tracking.value.status] || '🚁'
})
const statusText = computed(() => {
  if (['dispatched', 'in_transit'].includes(tracking.value.status)) return '正在全速配送中...'
  if (tracking.value.status === 'delivered') return '货物已安全送达'
  if (tracking.value.status === 'created') return '等待支付'
  if (tracking.value.status === 'paid') return '云端调度备货中'
  if (tracking.value.status === 'confirmed') return '交易已成功完成'
  return '订单准备中'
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

function formatTimeParts(timeStr: string) {
  if (!timeStr) return { t: '', dt: '' }
  let formatted = timeStr
  if (formatted && !formatted.endsWith('Z') && !formatted.includes('+')) {
    formatted += 'Z'
  }
  const date = new Date(formatted)
  const isInvalid = isNaN(date.getTime())
  if (isInvalid) return { t: '', dt: '' }
  const m = (date.getMonth() + 1).toString().padStart(2, '0')
  const d = date.getDate().toString().padStart(2, '0')
  const hh = date.getHours().toString().padStart(2, '0')
  const mm = date.getMinutes().toString().padStart(2, '0')
  return { t: `${hh}:${mm}`, dt: `${m}/${d}` }
}

const timeline = computed(() => {
  const events: any[] = []
  const d = tracking.value
  
  function pushD(timeStr: string, title: string, desc: string, isActive: boolean = false) {
    const { t, dt } = formatTimeParts(timeStr)
    events.push({ time: t, date: dt, title, desc, isActive })
  }

  if (d.created_at) pushD(d.created_at, '订单已创建', '系统已确认您的配送请求', false)
  if (d.paid_at) pushD(d.paid_at, '支付已完成', '冷链中心自动接单', false)
  if (d.status === 'paid' && !d.dispatched_at) pushD('', '分拣装箱中', '货物即将搭载无人机', true)
  if (d.dispatched_at) pushD(d.dispatched_at, '无人机已起飞', '正在全速飞往您的位置', ['dispatched', 'in_transit'].includes(d.status))
  if (d.delivered_at) pushD(d.delivered_at, '已送达', '已安全降落至接收仓', d.status === 'delivered')
  
  if (d.eta_minutes && ['dispatched', 'in_transit'].includes(d.status)) {
    pushD('', `预计 ${d.eta_minutes} 分钟后送达`, '', false)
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
    if (res?.data) tracking.value = Object.assign({}, tracking.value, res.data)
  } catch {}
}
</script>

<style scoped>
.tracking-page {
  min-height: 100vh;
  position: relative;
  background: #f1f5f9;
  padding-bottom: 60rpx;
}
.bg-layer {
  position: fixed; inset: 0;
  background: linear-gradient(135deg, #e0e7ff 0%, #dbeafe 40%, #eff6ff 100%);
  z-index: 0;
}
.bg-layer::before {
  content: '';
  position: absolute; top: 0; right: 0;
  width: 600rpx; height: 600rpx;
  background: radial-gradient(circle, rgba(96, 165, 250, 0.15) 0%, transparent 70%);
  border-radius: 50%;
  transform: translate(30%, -30%);
}
.glass {
  background: rgba(255,255,255,0.65);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.8);
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06), inset 0 2rpx 0 rgba(255,255,255,0.5);
  border-radius: 36rpx;
}
.tk-header {
  position: relative; z-index: 10;
  padding: 40rpx 40rpx 20rpx;
  display: flex; justify-content: space-between; align-items: flex-start;
}
.status-hero { display: flex; align-items: center; gap: 30rpx; }
.sh-icon-wrap {
  width: 100rpx; height: 100rpx;
  background: linear-gradient(135deg, #60a5fa, #3b82f6);
  border-radius: 30rpx;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 10rpx 30rpx rgba(59, 130, 246, 0.3);
}
.sh-icon-wrap.pulse { animation: pulseBg 2s infinite cubic-bezier(0.4, 0, 0.2, 1); }
@keyframes pulseBg {
  0% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
  70% { box-shadow: 0 0 0 20rpx rgba(59, 130, 246, 0); }
  100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
}
.sh-emoji { font-size: 50rpx; }
.sh-title { font-size: 36rpx; font-weight: 800; color: #1e293b; display: block; margin-bottom: 8rpx; }
.sh-order { font-size: 24rpx; color: #64748b; font-weight: 600; }
.mono { font-family: monospace; font-size: 26rpx; color: #475569; background: rgba(0,0,0,0.04); padding: 2rpx 8rpx; border-radius: 8rpx; }

.eta-box {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 16rpx 24rpx; border-radius: 28rpx;
  background: rgba(255,255,255,0.85); border: 2rpx solid #e2e8f0;
}
.eta-val { display: flex; align-items: baseline; gap: 4rpx; }
.en-num { font-size: 40rpx; font-weight: 900; color: #3b82f6; line-height: 1; }
.en-unit { font-size: 20rpx; font-weight: 800; color: #3b82f6; }
.eta-lab { font-size: 20rpx; color: #64748b; font-weight: 700; margin-top: 4rpx; }

.tk-section { position: relative; z-index: 10; padding: 30rpx 40rpx 0; }
.sec-head { display: flex; align-items: center; gap: 12rpx; margin-bottom: 24rpx; padding-left: 10rpx; }
.sh-icon { font-size: 32rpx; }
.sh-text { font-size: 30rpx; font-weight: 800; color: #1e293b; }

.data-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24rpx; }
.d-card { padding: 32rpx; display: flex; flex-direction: column; justify-content: space-between; }
.dc-top { display: flex; align-items: center; gap: 12rpx; margin-bottom: 20rpx; }
.dc-icon { font-size: 36rpx; opacity: 0.9; }
.dc-lab { font-size: 24rpx; color: #64748b; font-weight: 700; }
.dc-val { font-size: 40rpx; font-weight: 800; color: #1e293b; letter-spacing: -0.5px; }
.dc-val .u { font-size: 22rpx; color: #94a3b8; font-weight: 600; margin-left: 6rpx; }
.text-danger { color: #ef4444; }
.mt-4 { margin-top: 24rpx; }

.battery-bar, .temp-bar { padding: 32rpx; }
.bb-info, .tb-info { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20rpx; }
.bi-icon, .tb-icon { font-size: 32rpx; margin-right: 12rpx; }
.bi-lab, .tb-lab { font-size: 26rpx; font-weight: 700; color: #334155; flex: 1; }
.bb-right { display: flex; align-items: center; gap: 20rpx; }
.bb-track, .tb-track { flex: 1; height: 16rpx; background: rgba(0,0,0,0.05); border-radius: 100rpx; overflow: hidden; }
.bb-fill { height: 100%; background: linear-gradient(90deg, #34d399, #10b981); border-radius: 100rpx; transition: width 0.3s; }
.bb-fill.warning { background: linear-gradient(90deg, #f87171, #ef4444); }
.bb-val { font-size: 26rpx; font-weight: 800; color: #1e293b; min-width: 60rpx; text-align: right; }

.tb-status { display: flex; align-items: center; gap: 10rpx; padding: 6rpx 16rpx; border-radius: 20rpx; font-size: 22rpx; font-weight: 700; }
.tb-status.safe { background: rgba(16, 185, 129, 0.1); color: #10b981; }
.tb-status.danger { background: rgba(239, 68, 68, 0.1); color: #ef4444; }
.tb-status .dot { width: 10rpx; height: 10rpx; border-radius: 50%; }
.tb-status.safe .dot { background: #10b981; }
.tb-status.danger .dot { background: #ef4444; animation: blink 1s infinite; }
@keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }
.tb-fill { height: 100%; border-radius: 100rpx; transition: width 0.5s; }
.tb-fill.bg-safe { background: linear-gradient(90deg, #3b82f6, #06b6d4); }
.tb-fill.bg-danger { background: linear-gradient(90deg, #f87171, #ef4444); }

.tk-timeline-sec { padding-bottom: 60rpx; }
.timeline-box { padding: 40rpx; }
.tl-item { display: flex; position: relative; min-height: 120rpx; opacity: 0.6; transition: opacity 0.3s; }
.tl-item.active { opacity: 1; }
.tl-timebox { width: 100rpx; padding-top: 4rpx; text-align: right; }
.tt-time { font-size: 26rpx; font-weight: 800; color: #1e293b; display: block; }
.tt-date { font-size: 20rpx; font-weight: 600; color: #94a3b8; display: block; margin-top: 4rpx; }

.tl-mid { width: 60rpx; display: flex; flex-direction: column; align-items: center; position: relative; }
.tm-dot-wrap { position: relative; width: 20rpx; height: 20rpx; margin-top: 10rpx; }
.tm-dot { width: 20rpx; height: 20rpx; border-radius: 50%; background: #cbd5e1; border: 4rpx solid #f1f5f9; position: relative; z-index: 2; }
.tl-item.active .tm-dot { background: #3b82f6; border-color: #bfdbfe; }
.tm-pulse { position: absolute; inset: -10rpx; border-radius: 50%; background: rgba(59, 130, 246, 0.3); animation: tlPulse 1.5s infinite; z-index: 1; }
@keyframes tlPulse { 0% { transform: scale(0.5); opacity: 1; } 100% { transform: scale(2); opacity: 0; } }
.tm-line { flex: 1; width: 4rpx; background: rgba(203, 213, 225, 0.5); margin: 8rpx 0; border-radius: 4rpx; }

.tl-content { flex: 1; padding-bottom: 40rpx; padding-left: 10rpx; }
.tc-title { font-size: 28rpx; font-weight: 800; color: #1e293b; display: block; }
.tc-desc { font-size: 24rpx; font-weight: 600; color: #64748b; margin-top: 8rpx; display: block; line-height: 1.4; }

.modal-mask { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.7); backdrop-filter: blur(10px); z-index: 999; display: flex; align-items: center; justify-content: center; }
.modal-content { width: 80%; padding: 50rpx 40rpx; text-align: center; }
.mh-title { font-size: 36rpx; font-weight: 800; color: #1e293b; }
.proof-photo { width: 100%; height: 340rpx; border-radius: 20rpx; background: #e2e8f0; margin: 30rpx 0 20rpx; }
.mb-desc { font-size: 26rpx; color: #64748b; font-weight: 600; }
.btn-primary { background: linear-gradient(135deg, #3b82f6, #2563eb); border-radius: 100rpx; height: 90rpx; display: flex; align-items: center; justify-content: center; margin-top: 40rpx; box-shadow: 0 10rpx 20rpx rgba(37, 99, 235, 0.3); }
.btn-primary text { font-size: 30rpx; font-weight: 800; color: #fff; }
.bottom-spacer { height: 40rpx; }
</style>
