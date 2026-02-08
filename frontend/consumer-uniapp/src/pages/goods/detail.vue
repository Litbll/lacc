<template>
  <view class="container fade-in">
    <!-- Image Gallery -->
    <view class="gallery" :style="{ background: product.color }">
      <view class="badge glass">低空极速达 · 已保鲜</view>
    </view>

    <!-- Content -->
    <view class="content">
      <view class="price-section">
        <text class="symbol">¥</text>
        <text class="price">{{ product.price }}</text>
        <view class="tag">产地直发</view>
      </view>

      <text class="name">{{ product.name }}</text>
      <text class="desc">济南同城低空专线配送，全程智能冷链监测。口感清甜脆嫩，营养不流失。</text>

      <view class="divider"></view>

      <!-- Logistics Info -->
      <view class="info-list">
        <view class="info-item">
          <text class="label">配送</text>
          <text class="val">无人机配送 (预计30分钟达)</text>
        </view>
        <view class="info-item">
          <text class="label">温控</text>
          <text class="val">全程 2°C - 8°C 恒温冷链</text>
        </view>
      </view>

      <view class="divider"></view>

      <!-- Details -->
      <view class="detail-text">
        <view class="section-title">商品详情</view>
        <text>这是一段模拟的详细描述文案，展示商品的核心价值和溯源信息。我们坚持使用无人机配送，旨在为您提供极致的鲜活体验。</text>
      </view>
    </view>

    <!-- Bottom Action Bar -->
    <view class="action-bar glass">
      <view class="icon-group">
        <view class="icon-item">
          <uni-icons type="chat" size="20" color="#475569"></uni-icons>
          <text>客服</text>
        </view>
        <view class="icon-item" @click="goToCart">
          <uni-icons type="cart" size="20" color="#475569"></uni-icons>
          <text>购物车</text>
        </view>
      </view>
      <view class="btn-group">
        <view class="btn btn-secondary" @click="addToCart">加入购物车</view>
        <view class="btn btn-primary" @click="buyNow">立即购买</view>
      </view>
    </view>
    
    <view class="safe-area"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { onLoad } from '@dcloudio/uni-app';

const product = ref({
  id: 0,
  name: '烟台红富士',
  price: '49.9',
  color: '#fee2e2'
});

onLoad((options) => {
  if (options && options.id) {
    // In real app, fetch by id. Here we just set name for demo.
    product.value.id = Number(options.id);
  }
});

function goToCart() {
  uni.switchTab({ url: '/pages/cart/cart' });
}

function addToCart() {
  uni.showToast({ title: '已加入购物车', icon: 'success' });
}

function buyNow() {
  uni.navigateTo({ url: '/pages/order/checkout' });
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
  padding-bottom: 120rpx;
}

.gallery {
  height: 600rpx;
  position: relative;
  
  .badge {
    position: absolute;
    bottom: 30rpx;
    right: 30rpx;
    padding: 10rpx 24rpx;
    border-radius: 99rpx;
    font-size: 20rpx;
    color: #fff;
    background: rgba($primary, 0.6);
  }
}

.content {
  margin-top: -40rpx;
  background: #fff;
  border-radius: 40rpx 40rpx 0 0;
  padding: 40rpx;
  position: relative;
  z-index: 10;

  .price-section {
    display: flex;
    align-items: flex-end;
    gap: 8rpx;
    margin-bottom: 20rpx;

    .symbol { font-size: 32rpx; color: $primary; font-weight: 800; padding-bottom: 6rpx; }
    .price { font-size: 56rpx; color: $primary; font-weight: 800; }
    .tag {
      margin-left: 20rpx;
      padding: 4rpx 16rpx;
      background: #f1f5f9;
      color: #64748b;
      font-size: 20rpx;
      border-radius: 8rpx;
      margin-bottom: 12rpx;
    }
  }

  .name {
    font-size: 44rpx;
    font-weight: 800;
    color: $text-main;
    display: block;
    margin-bottom: 16rpx;
  }

  .desc {
    font-size: 26rpx;
    color: $text-muted;
    line-height: 1.6;
  }

  .divider {
    height: 1px;
    background: #f1f5f9;
    margin: 40rpx 0;
  }
}

.info-list {
  .info-item {
    display: flex;
    margin-bottom: 20rpx;
    font-size: 26rpx;
    
    .label { width: 120rpx; color: $text-muted; }
    .val { color: $text-main; font-weight: 600; }
  }
}

.detail-text {
  .section-title {
    font-size: 32rpx;
    font-weight: 800;
    margin-bottom: 24rpx;
  }
  text {
    font-size: 26rpx;
    color: #475569;
    line-height: 1.8;
  }
}

.action-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 120rpx;
  background: rgba(255, 255, 255, 0.9);
  padding: 0 30rpx;
  @include safe-bottom;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(0,0,0,0.05);
  z-index: 100;

  .icon-group {
    display: flex;
    gap: 40rpx;
    
    .icon-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4rpx;
      text { font-size: 20rpx; color: #64748b; }
    }
  }

  .btn-group {
    display: flex;
    gap: 20rpx;
    flex: 1;
    margin-left: 60rpx;

    .btn {
      flex: 1;
      height: 80rpx;
      border-radius: 40rpx;
      display: grid;
      place-items: center;
      font-size: 26rpx;
      font-weight: 700;

      &-secondary {
        border: 1px solid $primary;
        color: $primary;
      }

      &-primary {
        background: $primary;
        color: #fff;
        box-shadow: 0 4px 12px $primary-glow;
      }
    }
  }
}

.safe-area { height: 40rpx; }
</style>
