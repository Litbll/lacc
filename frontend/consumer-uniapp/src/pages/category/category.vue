<template>
  <view class="container">
    <!-- Top Search Search: Unified Style -->
    <view class="search-header">
      <view class="search-bar glass-light">
        <uni-icons type="search" size="16" color="#94a3b8"></uni-icons>
        <text class="placeholder">搜索你想要的鲜活...</text>
      </view>
    </view>

    <view class="content-body">
      <!-- Sidebar with Emojis -->
      <scroll-view class="sidebar" scroll-y>
        <view 
          v-for="(item, index) in categories" 
          :key="index"
          class="sidebar-item"
          :class="{ active: activeIndex === index }"
          @click="activeIndex = index"
        >
          <view class="indicator" v-if="activeIndex === index"></view>
          <text class="emoji">{{ item.emoji }}</text>
          <text class="label">{{ item.name }}</text>
        </view>
      </scroll-view>

      <!-- Main Products Area -->
      <scroll-view class="main-content" scroll-y>
        <view class="category-banner" :style="{ background: currentCategory.gradient }">
          <text class="banner-title">{{ currentCategory.name }}</text>
          <text class="banner-desc">低空专线 · 极速达</text>
          <view class="banner-uav">🛸</view>
        </view>

        <view class="product-list">
          <view 
            v-for="p in currentCategory.products" 
            :key="p.id" 
            class="product-item"
            @click="goToDetail(p)"
          >
            <view class="product-img" :style="{ background: p.color }">
              <text class="img-emoji">{{ p.emoji }}</text>
            </view>
            <view class="product-info">
              <view>
                <text class="name">{{ p.name }}</text>
                <text class="desc">{{ p.desc }}</text>
              </view>
              <view class="price-row">
                <text class="price">¥{{ p.price }}</text>
                <view class="add-btn">
                  <uni-icons type="plus" color="#fff" size="14"></uni-icons>
                </view>
              </view>
            </view>
          </view>
          
          <view class="no-more" v-if="currentCategory.products.length < 5">—— 更多品质尖货在路上了 ——</view>
        </view>
        <view class="safe-area"></view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';

const activeIndex = ref(0);

const categories = [
  { 
    name: '时令鲜果', 
    emoji: '🍎',
    gradient: 'linear-gradient(135deg, #ff9a9e, #fecfef)',
    products: [
      { id: 1, name: '烟台红富士', desc: '脆甜多汁 基地直送', price: '49.9', color: '#fee2e2', emoji: '🍎' },
      { id: 5, name: '丹东红颜草莓', desc: '甜过初恋 产地直送', price: '68.0', color: '#fef2f2', emoji: '🍓' },
      { id: 7, name: '佳沛阳光金果', desc: '维C之王 五星推荐', price: '59.0', color: '#fffbeb', emoji: '🥝' },
      { id: 8, name: '智利车厘子', desc: 'JJJ级 极致新鲜', price: '199.0', color: '#fdf2f8', emoji: '🍒' }
    ] 
  },
  { 
    name: '肉禽蛋奶', 
    emoji: '🥩',
    gradient: 'linear-gradient(135deg, #ffecd2, #fcb69f)',
    products: [
      { id: 4, name: '内蒙古羔羊排', desc: '鲜美紧致 肥而不腻', price: '128.0', color: '#fff1f2', emoji: '🐑' },
      { id: 9, name: '澳洲M5和牛', desc: '大理石花纹 鲜活切配', price: '258.0', color: '#fef2f2', emoji: '🥩' }
    ] 
  },
  { 
    name: '海鲜水产', 
    emoji: '🦞',
    gradient: 'linear-gradient(135deg, #a1c4fd, #c2e9fb)',
    products: [
      { id: 2, name: '深海大黄鱼', desc: '2条装 充氧顺丰', price: '88.0', color: '#eff6ff', emoji: '🐟' },
      { id: 10, name: '波士顿大龙虾', desc: '500g+ 生猛鲜活', price: '188.0', color: '#f0f9ff', emoji: '🦞' }
    ] 
  },
  { 
    name: '基地蔬菜', 
    emoji: '🥬',
    gradient: 'linear-gradient(135deg, #d4fc79, #96e6a1)',
    products: [
      { id: 3, name: '有机时蔬礼包', desc: '5kg装 晨采直发', price: '29.9', color: '#f0fdf4', emoji: '🥗' }
    ] 
  }
];

const currentCategory = computed(() => categories[activeIndex.value]);

function goToDetail(p: any) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${p.id}` });
}
</script>

<style lang="scss" scoped>
.container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #fff;
}

.search-header {
  padding: 20rpx 30rpx;
  background: #fff;
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  height: 72rpx;
  padding: 0 30rpx;
  background: #f1f5f9;
  border-radius: 36rpx;
  
  .placeholder { font-size: 24rpx; color: #94a3b8; }
}

.content-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  width: 180rpx;
  background: #f8fafc;
  height: 100%;

  .sidebar-item {
    height: 120rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8rpx;
    position: relative;
    transition: all 0.2s;

    .emoji { font-size: 32rpx; opacity: 0.6; }
    .label { font-size: 24rpx; color: #64748b; font-weight: 500; }

    &.active {
      background: #fff;
      .emoji { opacity: 1; transform: scale(1.2); }
      .label { color: $primary; font-weight: 800; }
      
      .indicator {
        position: absolute;
        left: 0;
        width: 8rpx;
        height: 40rpx;
        background: $primary;
        border-radius: 0 4rpx 4rpx 0;
      }
    }
  }
}

.main-content {
  flex: 1;
  padding: 30rpx;
}

.category-banner {
  height: 180rpx;
  border-radius: 30rpx;
  padding: 40rpx;
  color: #fff;
  position: relative;
  overflow: hidden;
  margin-bottom: 40rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.05);

  .banner-title { font-size: 40rpx; font-weight: 900; display: block; }
  .banner-desc { font-size: 20rpx; opacity: 0.8; margin-top: 8rpx; display: block; }
  .banner-uav { position: absolute; right: -10rpx; bottom: -10rpx; font-size: 120rpx; opacity: 0.2; transform: rotate(-15deg); }
}

.product-item {
  display: flex;
  gap: 24rpx;
  margin-bottom: 40rpx;
  
  .product-img {
    width: 170rpx;
    height: 170rpx;
    border-radius: 24rpx;
    flex-shrink: 0;
    display: grid;
    place-items: center;
    .img-emoji { font-size: 80rpx; }
  }

  .product-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 6rpx 0;

    .name { font-size: 28rpx; font-weight: 800; color: #1e1b4b; }
    .desc { font-size: 22rpx; color: #94a3b8; margin-top: 6rpx; display: block; }
    
    .price-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .price { font-size: 34rpx; font-weight: 900; color: $primary; }
      .add-btn {
        width: 48rpx;
        height: 48rpx;
        background: #f1f5f9;
        border-radius: 12rpx;
        display: grid;
        place-items: center;
        .uni-icons { color: $primary !important; }
      }
    }
  }
}

.no-more {
  text-align: center;
  padding: 40rpx 0;
  font-size: 22rpx;
  color: #cbd5e1;
}

.safe-area { height: 60rpx; }
</style>
