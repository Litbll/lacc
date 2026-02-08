<template>
  <view class="container">
    <!-- Map Container (High Density GIS) -->
    <view class="map-container">
      <!-- In real mini-program, use <map> component. 
           For H5/Web simulation, we use the library we set up. -->
      <view class="map-placeholder">
        <text class="status-badge glass">🛸 无人机飞行中</text>
        <view class="marker drone"></view>
        <view class="marker target"></view>
        <svg class="track-svg" width="100%" height="100%">
          <path d="M50,100 Q150,50 300,200" stroke="#6366f1" stroke-width="3" fill="none" stroke-dasharray="5,5" />
        </svg>
      </view>
    </view>

    <!-- Content Overlays -->
    <view class="header-overlay" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="back-btn glass" @click="goBack">
        <uni-icons type="left" size="20" color="#1e293b"></uni-icons>
      </view>
      <view class="title-box glass">
        <text class="main">预计 12 分钟后送达</text>
        <text class="sub">物流单号: LACC-9527-UAV</text>
      </view>
    </view>

    <!-- Floating Stats Panel -->
    <view class="stats-panel glass">
      <view class="stat-item">
        <text class="label">当前高度</text>
        <text class="val">45.2m</text>
      </view>
      <view class="divider-v"></view>
      <view class="stat-item">
        <text class="label">实时风速</text>
        <text class="val">3.2m/s</text>
      </view>
      <view class="divider-v"></view>
      <view class="stat-item">
        <text class="label">环境温度</text>
        <text class="val highlight">4.2℃</text>
      </view>
    </view>

    <!-- Bottom Detail Panel -->
    <view class="detail-panel glass fade-in">
      <view class="handle"></view>
      <view class="order-simple">
        <view class="goods-circle"></view>
        <view class="text-meta">
          <text class="title">正在为您极速派送</text>
          <text class="desc">无人机 [M300-Pro] 已从济南1号站起飞</text>
        </view>
        <view class="call-btn">
          <uni-icons type="chat" size="20" color="#6366f1"></uni-icons>
        </view>
      </view>

      <view class="timeline">
        <view class="time-node active">
          <view class="dot"></view>
          <view class="node-content">
            <text class="state">无人机配送中</text>
            <text class="time">14:32 - 济南经十路上空</text>
          </view>
        </view>
        <view class="time-node">
          <view class="dot"></view>
          <view class="node-content">
            <text class="state">已装载并起飞</text>
            <text class="time">14:28 - 济南1号配送站</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';

const statusBarHeight = ref(0);

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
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
}

.map-placeholder {
  width: 100%;
  height: 100%;
  background: #1e293b; // Sky dark blue
  position: relative;
  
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

// Markers Simulation
.marker {
  position: absolute;
  width: 40rpx;
  height: 40rpx;
  border-radius: 50%;
  
  &.drone {
    background: $primary;
    box-shadow: 0 0 20rpx $primary;
    top: 400rpx;
    left: 200rpx;
    &::after {
      content: '🛸';
      position: absolute;
      top: -40rpx;
      left: -10rpx;
      font-size: 40rpx;
    }
  }

  &.target {
    background: $danger;
    top: 600rpx;
    left: 500rpx;
    &::after {
      content: '📍';
      position: absolute;
      top: -40rpx;
      left: -10rpx;
      font-size: 40rpx;
    }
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
