<template>
  <view class="container">
    
        <view class="map-container">
      <map
        class="map-view"
        :latitude="mapCenter.lat"
        :longitude="mapCenter.lng"
        :markers="mapMarkers"
        :polyline="routePolyline"
        :include-points="includePoints"
        :scale="mapScale"
        show-location
      />
      <view class="map-overlay">
        <text class="status-badge glass">🛸 {{ statusBadge }}</text>
      </view>
    </view>

    
    <view class="header-overlay" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="back-btn glass" @click="goBack">
        <uni-icons type="left" size="20" color="#1e293b"></uni-icons>
      </view>
      <view class="title-box glass">
        <text class="main">{{ etaText }}</text>
        <text class="sub">{{ orderLabel }}</text>
      </view>
    </view>

    
    <view class="stats-panel glass">
      <view class="stat-item">
        <text class="label">当前高度</text>
        <text class="val">{{ altitudeText }}</text>
      </view>
      <view class="divider-v"></view>
      <view class="stat-item">
        <text class="label">实时风�?</text>
        <text class="val">{{ speedText }}</text>
      </view>
      <view class="divider-v"></view>
      <view class="stat-item">
        <text class="label">环境温度</text>
        <text class="val highlight">{{ temperatureText }}</text>
      </view>
    </view>

    
    <view class="detail-panel glass fade-in">
      <view class="handle"></view>
      <view class="order-simple">
        <view class="goods-circle"></view>
        <view class="text-meta">
          <text class="title">{{ detailTitle }}</text>
          <text class="desc">{{ detailDesc }}</text>
        </view>
        <view class="call-btn">
          <uni-icons type="chat" size="20" color="#6366f1"></uni-icons>
        </view>
      </view>

      <view class="timeline">
        <view v-for="(item, idx) in timeline" :key="idx" class="time-node" :class="{ active: idx === 0 }">
          <view class="dot"></view>
          <view class="node-content">
            <text class="state">{{ item.state }}</text>
            <text v-if="item.time" class="time">{{ item.time }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue';
import { onLoad, onShow, onHide, onUnload } from '@dcloudio/uni-app';

import { getOrderTracking, type OrderTracking } from '@/api/order';

const statusBarHeight = ref(0);
const orderId = ref<number | null>(null);
const tracking = ref<OrderTracking | null>(null);
const pollTimer = ref<number | null>(null);

const defaultCenter = { lat: 39.90923, lng: 116.397428 };

const dronePos = computed(() => {
  const d = tracking.value?.drone;
  if (!d || d.lat == null || d.lng == null) return null;
  return { lat: d.lat, lng: d.lng };
});

const destination = computed(() => {
  if (tracking.value?.destination) return tracking.value.destination;
  const pts = tracking.value?.route || [];
  if (!pts.length) return null;
  const last = pts[pts.length - 1];
  return { lat: last.lat, lng: last.lng };
});

const origin = computed(() => tracking.value?.origin || null);

const mapCenter = computed(() => {
  return dronePos.value || destination.value || defaultCenter;
});

const mapScale = computed(() => (dronePos.value ? 15 : 12));

const mapMarkers = computed(() => {
  const markers: Array<any> = [];
  if (origin.value) {
    markers.push({
      id: 1,
      latitude: origin.value.lat,
      longitude: origin.value.lng,
      iconPath: '/static/icons/setting.png',
      width: 26,
      height: 26,
    });
  }
  if (destination.value) {
    markers.push({
      id: 2,
      latitude: destination.value.lat,
      longitude: destination.value.lng,
      iconPath: '/static/icons/address.png',
      width: 28,
      height: 28,
    });
  }
  if (dronePos.value) {
    markers.push({
      id: 3,
      latitude: dronePos.value.lat,
      longitude: dronePos.value.lng,
      iconPath: '/static/icons/express.png',
      width: 30,
      height: 30,
    });
  }
  return markers;
});

const routePolyline = computed(() => {
  const pts = (tracking.value?.route || []).map((p) => ({
    latitude: p.lat,
    longitude: p.lng,
  }));
  if (!pts.length) return [];
  return [
    {
      points: pts,
      color: '#6366f1',
      width: 4,
      dottedLine: true,
      arrowLine: true,
    },
  ];
});

const includePoints = computed(() => {
  const pts: Array<{ latitude: number; longitude: number }> = [];
  if (origin.value) pts.push({ latitude: origin.value.lat, longitude: origin.value.lng });
  if (destination.value) pts.push({ latitude: destination.value.lat, longitude: destination.value.lng });
  if (dronePos.value) pts.push({ latitude: dronePos.value.lat, longitude: dronePos.value.lng });
  return pts;
});

const statusLabels: Record<string, string> = {
  created: '待支�?,
  pending: '待处�?,
  paid: '待派�?,
  dispatched: '已派�?,
  in_transit: '配送中',
  delivered: '已送达',
  cancelled: '已取�?,
};

const statusLabel = computed(() => {
  if (!tracking.value) return '正在加载';
  return statusLabels[tracking.value.status] || tracking.value.status;
});

const statusBadge = computed(() => {
  if (!tracking.value) return '正在加载';
  if (tracking.value.status === 'delivered' || tracking.value.status === 'cancelled') return statusLabel.value;
  if (!tracking.value.drone) return '暂无无人机轨�?;
  return statusLabel.value;
});

const etaText = computed(() => {
  if (!tracking.value) return '正在加载轨迹';
  if (tracking.value.status === 'delivered') return '订单已送达';
  if (tracking.value.status === 'cancelled') return '订单已取�?;
  if (!tracking.value.drone) return '等待无人机派�?;
  if (tracking.value.eta_minutes) return `预计 ${tracking.value.eta_minutes} 分钟后送达`;
  return '正在配送中';
});

const orderLabel = computed(() => {
  if (orderId.value) return `订单�? ${orderId.value}`;
  return '订单轨迹';
});

function formatMetric(value: number | null | undefined, unit: string, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return '--';
  return `${Number(value).toFixed(digits)}${unit}`;
}

const altitudeText = computed(() => formatMetric(tracking.value?.drone?.altitude_m, 'm'));
const speedText = computed(() => formatMetric(tracking.value?.drone?.speed_mps, 'm/s'));
const temperatureText = computed(() => formatMetric(tracking.value?.temperature_c, '�?));

const detailTitle = computed(() => {
  if (!tracking.value) return '正在加载轨迹';
  if (tracking.value.status === 'delivered') return '订单已送达';
  if (tracking.value.status === 'cancelled') return '订单已取�?;
  if (!tracking.value.drone) return '等待无人机派�?;
  return '正在为您极速派�?;
});

const detailDesc = computed(() => {
  if (!tracking.value) return '正在获取实时数据';
  const droneId = tracking.value.drone?.drone_id;
  if (!droneId) return '系统正在分配无人机或生成航线';
  const pointCount = tracking.value.route?.length || 0;
  return pointCount
    ? `无人�?#${droneId} 已生成航线，�?${pointCount} 个节点`
    : `无人�?#${droneId} 正在配送中`;
});

function formatTime(value?: string | null): string {
  if (!value) return '';
  const d = new Date(value);
  if (Number.isNaN(d.getTime())) return '';
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

const timeline = computed(() => {
  if (!tracking.value) return [{ state: '暂无轨迹信息', time: '' }];
  const items: Array<{ state: string; time: string }> = [];
  if (tracking.value.last_update) {
    items.push({ state: statusLabel.value, time: formatTime(tracking.value.last_update) });
  }
  for (const alert of tracking.value.alerts || []) {
    items.push({ state: alert.message || '温控异常提醒', time: formatTime(alert.created_at) });
  }
  if (!items.length) items.push({ state: '暂无轨迹信息', time: '' });
  return items;
});

async function loadTracking() {
  if (!orderId.value) return;
  try {
    tracking.value = await getOrderTracking(orderId.value);
  } catch (e) {
    console.error('加载轨迹失败:', e);
  }
}
function startPolling() {
  stopPolling();
  pollTimer.value = setInterval(loadTracking, 5000) as unknown as number;
}

function stopPolling() {
  if (pollTimer.value) {
    clearInterval(pollTimer.value);
    pollTimer.value = null;
  }
}

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
});

onLoad((options: any) => {
  const id = options?.orderId || options?.id;
  if (id) orderId.value = Number(id);
  loadTracking();
});

onShow(() => {
  loadTracking();
  startPolling();
});

onHide(() => {
  stopPolling();
});

onUnload(() => {
  stopPolling();
});

function goBack() {
  uni.navigateBack();
}
</script>

<style lang="scss" scoped>
.container {
  height: 100vh;
  position: relative;
  overflow: hidden;
  background: #0f172a;
}

.map-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.map-view {
  width: 100%;
  height: 100%;
}

.map-overlay {
  position: absolute;
  inset: 0;
  pointer-events: none;

  .status-badge {
    position: absolute;
    top: 250rpx;
    left: 50%;
    transform: translateX(-50%);
    z-index: 10;
    padding: 12rpx 30rpx;
    border-radius: 99rpx;
    color: #fff;
    font-size: 24rpx;
    font-weight: 700;
  }
}
.header-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  padding: 20rpx 30rpx;
  display: flex;
  gap: 20rpx;
  z-index: 100;

  .back-btn {
    width: 80rpx;
    height: 80rpx;
    border-radius: 20rpx;
    display: grid;
    place-items: center;
    background: rgba(255,255,255,0.7);
  }

  .title-box {
    flex: 1;
    height: 80rpx;
    border-radius: 20rpx;
    background: rgba(255,255,255,0.7);
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 0 24rpx;
    
    .main { font-size: 26rpx; font-weight: 800; color: #1e293b; }
    .sub { font-size: 18rpx; color: #64748b; margin-top: 2rpx; }
  }
}

.stats-panel {
  position: absolute;
  top: 220rpx;
  left: 30rpx;
  right: 30rpx;
  height: 120rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-around;
  background: rgba(255,255,255,0.8);
  z-index: 50;

  .stat-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4rpx;
    .label { font-size: 18rpx; color: #64748b; }
    .val { font-size: 28rpx; font-weight: 800; color: #1e293b; }
    .highlight { color: $primary; }
  }

  .divider-v { width: 1px; height: 40rpx; background: rgba(0,0,0,0.05); }
}

.detail-panel {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(255,255,255,0.9);
  border-top: 1px solid rgba(0,0,0,0.05);
  border-radius: 40rpx 40rpx 0 0;
  padding: 30rpx 40rpx 60rpx;
  @include safe-bottom;
  z-index: 100;

  .handle {
    width: 60rpx;
    height: 8rpx;
    background: #e2e8f0;
    border-radius: 4rpx;
    margin: 0 auto 30rpx;
  }
}

.order-simple {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-bottom: 40rpx;

  .goods-circle {
    width: 80rpx;
    height: 80rpx;
    border-radius: 40rpx;
    background: $primary-glow;
  }

  .text-meta {
    flex: 1;
    .title { font-size: 28rpx; font-weight: 800; display: block; }
    .desc { font-size: 22rpx; color: #64748b; margin-top: 4rpx; display: block; }
  }

  .call-btn {
    width: 72rpx;
    height: 72rpx;
    border-radius: 36rpx;
    background: #f1f5f9;
    display: grid;
    place-items: center;
  }
}

.timeline {
  .time-node {
    display: flex;
    gap: 30rpx;
    padding-bottom: 40rpx;
    position: relative;
    
    &::after {
      content: '';
      position: absolute;
      left: 10rpx;
      top: 30rpx;
      bottom: 0;
      width: 1px;
      background: #e2e8f0;
    }
    
    &:last-child::after { display: none; }

    .dot {
      width: 20rpx;
      height: 20rpx;
      border-radius: 10rpx;
      background: #cbd5e1;
      margin-top: 10rpx;
      z-index: 2;
    }

    &.active {
      .dot { background: $primary; box-shadow: 0 0 10rpx $primary; }
      .state { color: $primary; font-weight: 800; }
    }

    .node-content {
      .state { font-size: 26rpx; display: block; }
      .time { font-size: 22rpx; color: #94a3b8; margin-top: 4rpx; display: block; }
    }
  }
}
</style>




