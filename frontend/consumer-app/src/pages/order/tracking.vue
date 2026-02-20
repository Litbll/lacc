<template>
  <view class="tracking-page page-container">
    <!-- Status Header -->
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

    <!-- Real-time Data Panel -->
    <view class="card">
      <text class="text-bold mb-md" style="display:block;">📊 实时数据</text>
      <view class="data-grid">
        <view class="data-item">
          <text class="data-icon">🧊</text>
          <text class="data-value" :class="{ 'text-danger': tempAnomaly }">{{ tracking.temperature_c?.toFixed(1) || '--' }}°C</text>
          <text class="data-label">箱内温度</text>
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
        <view class="data-item">
          <text class="data-icon">🔋</text>
          <text class="data-value" :class="{ 'text-warning': (tracking.battery_pct || 0) < 20 }">{{ tracking.battery_pct || '--' }}%</text>
          <text class="data-label">电量</text>
        </view>
      </view>

      <!-- Temperature indicator -->
      <view class="temp-bar mt-md" v-if="tracking.temperature_c != null">
        <view class="temp-fill" :style="{ width: tempPercent + '%' }" :class="tempAnomaly ? 'temp-danger' : 'temp-normal'"></view>
        <text class="temp-text text-sm">{{ tempAnomaly ? '⚠️ 温度异常' : '✅ 温度正常' }}</text>
      </view>
    </view>

    <!-- Timeline -->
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
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const orderId = ref(0)
const tracking = ref<any>({})
let pollTimer: any = null

const statusText = computed(() => {
  if (tracking.value.status === 'dispatched') return '正在配送中'
  if (tracking.value.status === 'delivered') return '已送达'
  return '准备中'
})

const tempAnomaly = computed(() => {
  const t = tracking.value.temperature_c
  if (t == null) return false
  // Simple check: if temp > 10 or < -25, consider anomaly
  return t > 10 || t < -25
})

const tempPercent = computed(() => {
  const t = tracking.value.temperature_c || 0
  // Map -25~15 range to 0~100%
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

onLoad((query: any) => {
  orderId.value = Number(query?.id || 0)
  loadTracking()
  pollTimer = setInterval(loadTracking, 3000)
})

onUnmounted(() => { if (pollTimer) clearInterval(pollTimer) })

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

/* Timeline */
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
</style>
