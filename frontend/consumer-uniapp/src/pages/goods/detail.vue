<template>
  <view class="container fade-in">
    <!-- Immersive Header/Gallery -->
    <view class="hero-section" :style="{ background: product.color || '#f1f5f9' }">
      <view class="back-btn glass" @click="goBack" :style="{ top: statusBarHeight + 10 + 'px' }">
        <uni-icons type="left" size="20" color="#1e1b4b"></uni-icons>
      </view>
      
      <view class="main-image-box">
        <image v-if="product.image_url" class="product-img" :src="product.image_url" mode="aspectFit"></image>
        <text v-else class="product-emoji">{{ product.emoji || '📦' }}</text>
      </view>
      
      <view class="floating-badge glass pressable">
        <uni-icons type="checkbox-filled" size="14" color="#6366f1"></uni-icons>
        <text>100% 鲜活 · 济南低空直送</text>
      </view>
    </view>

    <!-- Content Card -->
    <view class="content-card">
      <view class="price-bar">
        <view class="price-val">
          <text class="symbol">¥</text>
          <text class="num">{{ product.price }}</text>
        </view>
        <view class="origin-tag">产地直选</view>
      </view>

      <view class="title-row">
        <text class="product-name">{{ product.name }}</text>
        <view class="share-box">
          <uni-icons type="redo" size="20" color="#94a3b8"></uni-icons>
        </view>
      </view>
      
      <text class="product-desc">{{ product.description }}</text>

      <!-- Logistics Highlights -->
      <view class="logistics-grid">
        <view class="log-card">
          <view class="icon-bg" style="background: #eef2ff">
            <uni-icons type="paperplane-filled" size="20" color="#6366f1"></uni-icons>
          </view>
          <view class="text-info">
            <text class="label">急速送达</text>
            <text class="val">最快 30 分钟直达您手中</text>
          </view>
        </view>
        <view class="log-card">
          <view class="icon-bg" style="background: #ecfdf5">
            <uni-icons type="snow-filled" size="20" color="#10b981"></uni-icons>
          </view>
          <view class="text-info">
            <text class="label">冷链温控</text>
            <text class="val">全程 2°C 至 8°C</text>
          </view>
        </view>
      </view>

      <view class="section-divider"></view>

      <!-- Detailed Specs -->
      <view class="specs-box">
        <view class="spec-row">
          <text class="s-label">冷链类型</text>
          <text class="s-val">{{ product.cold_chain_type || '恒温' }}级速冻</text>
        </view>
        <view class="spec-row">
          <text class="s-label">库存状态</text>
          <text class="s-val">{{ (product.stock ?? 0) > 0 ? '现货极速发' : '下架中' }}</text>
        </view>
        <view class="spec-row">
          <text class="s-label">配送范围</text>
          <text class="s-val">济南同城经十路沿线</text>
        </view>
      </view>

      <view class="section-divider"></view>

      <!-- Rich Text Area Placeholder -->
      <view class="rich-details">
        <view class="detail-title">商品溯源</view>
        <view class="trace-image">
          <view class="trace-pattern"></view>
          <text class="trace-label">每一个细节，都为您层层把关</text>
        </view>
        <text class="rich-content">
          LACC 坚持从源头直采，通过先进的低空物流网络，在最短时间内将每一份鲜活送至您的手中。
          我们的无人机配送系统配备了精密的冷链保鲜舱，确保从仓库到收货柜的每一公里，都在理想的温度范围内。
        </text>
      </view>
    </view>

    <!-- Action Bar -->
    <view class="action-bar-wrapper">
      <view class="action-bar glass">
        <view class="left-tools">
          <view class="tool-btn" @click="goHome">
            <uni-icons type="home" size="22" color="#475569"></uni-icons>
            <text>首页</text>
          </view>
          <view class="tool-btn" @click="goToCart">
            <view class="badge" v-if="cartCount > 0">{{ cartCount }}</view>
            <uni-icons type="cart" size="22" color="#475569"></uni-icons>
            <text>购物车</text>
          </view>
        </view>
        <view class="right-actions">
          <view class="btn-side pressable" @click="handleAdd">加入购物车</view>
          <view class="btn-main pressable" @click="handleBuy">立即购买</view>
        </view>
      </view>
    </view>
    <view class="safe-area-pad"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { onLoad } from '@dcloudio/uni-app';
import { getProductById, type Product } from '@/api/product';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { addToCart, getCartItems } from '@/utils/cart';

const { statusBarHeight } = useSystemInfo();

const product = ref<Partial<Product>>({
  name: '正在加载...',
  price: 0,
  description: '正在加载商品详情...',
  color: '#f8fafc',
  emoji: '📦'
});

const cartCount = ref(0);

async function loadProductData(id: number) {
  try {
    const data = await getProductById(id);
    product.value = {
      ...data,
      color: '#f8fafc', // Mock background
      emoji: ['🍒', '🐟', '🦞', '🥛', '🥬'][id % 5]
    };
  } catch (error) {
    console.error('Fetch detail error:', error);
    uni.showToast({ title: '加载失败', icon: 'none' });
  }
}

function updateCartCount() {
  const items = getCartItems();
  cartCount.value = items.reduce((sum, item) => sum + item.quantity, 0);
}

onLoad((options) => {
  if (options && options.id) {
    loadProductData(Number(options.id));
  }
  updateCartCount();
});

function goBack() { uni.navigateBack(); }
function goHome() { uni.switchTab({ url: '/pages/index/index' }); }
function goToCart() { uni.switchTab({ url: '/pages/cart/cart' }); }

function handleAdd() {
  if (product.value.id) {
    addToCart(product.value as Product, 1);
    updateCartCount();
    uni.showToast({ title: '已加入购物车', icon: 'success', duration: 1000 });
  }
}

function handleBuy() {
  handleAdd();
  setTimeout(() => {
    uni.switchTab({ url: '/pages/cart/cart' });
  }, 1000);
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #fff;
}

.hero-section {
  height: 700rpx;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;

  .back-btn {
    position: absolute;
    left: 40rpx;
    width: 80rpx;
    height: 80rpx;
    border-radius: 40rpx;
    display: grid;
    place-items: center;
    z-index: 100;
  }

  .main-image-box {
    width: 80%;
    height: 60%;
    display: grid;
    place-items: center;
    .product-img { width: 100%; height: 100%; }
    .product-emoji { font-size: 200rpx; }
  }

  .floating-badge {
    position: absolute;
    bottom: 80rpx;
    display: flex;
    align-items: center;
    gap: 12rpx;
    padding: 12rpx 32rpx;
    border-radius: 99rpx;
    font-size: 22rpx;
    font-weight: 700;
    color: #475569;
    box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.05);
  }
}

.content-card {
  margin-top: -60rpx;
  background: #fff;
  border-radius: 60rpx 60rpx 0 0;
  padding: 60rpx 44rpx;
  position: relative;
  z-index: 10;
  box-shadow: 0 -20rpx 60rpx rgba(0,0,0,0.03);

  .price-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32rpx;

    .price-val {
      .symbol { font-size: 36rpx; color: #6366f1; font-weight: 800; }
      .num { font-size: 64rpx; color: #6366f1; font-weight: 900; margin-left: 8rpx; }
    }
    
    .origin-tag {
      padding: 8rpx 24rpx;
      background: #f1f5f9;
      color: #64748b;
      font-size: 22rpx;
      font-weight: 700;
      border-radius: 12rpx;
    }
  }

  .title-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24rpx;

    .product-name {
      flex: 1;
      font-size: 48rpx;
      font-weight: 900;
      color: #1e1b4b;
      line-height: 1.2;
    }
    .share-box {
      width: 80rpx;
      height: 80rpx;
      display: grid;
      place-items: center;
    }
  }

  .product-desc {
    font-size: 28rpx;
    color: #64748b;
    line-height: 1.6;
    margin-bottom: 48rpx;
  }
}

.logistics-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24rpx;
  margin-bottom: 48rpx;

  .log-card {
    background: #f8fafc;
    padding: 24rpx;
    border-radius: 32rpx;
    display: flex;
    gap: 20rpx;
    align-items: center;

    .icon-bg {
      width: 72rpx;
      height: 72rpx;
      border-radius: 20rpx;
      display: grid;
      place-items: center;
    }
    
    .text-info {
      .label { font-size: 22rpx; color: #94a3b8; font-weight: 600; display: block; }
      .val { font-size: 24rpx; color: #1e1b4b; font-weight: 800; display: block; margin-top: 4rpx; }
    }
  }
}

.section-divider {
  height: 2rpx;
  background: #f1f5f9;
  margin: 48rpx 0;
}

.specs-box {
  .spec-row {
    display: flex;
    margin-bottom: 24rpx;
    font-size: 26rpx;
    .s-label { width: 160rpx; color: #94a3b8; font-weight: 600; }
    .s-val { color: #1e1b4b; font-weight: 700; }
  }
}

.rich-details {
  .detail-title { font-size: 34rpx; font-weight: 900; color: #1e1b4b; margin-bottom: 32rpx; }
  .trace-image {
    height: 300rpx;
    background: #f1f5f9;
    border-radius: 32rpx;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 32rpx;
    overflow: hidden;
    
    .trace-pattern {
      position: absolute;
      inset: 0;
      background-image: linear-gradient(45deg, rgba(0,0,0,0.02) 25%, transparent 25%, transparent 50%, rgba(0,0,0,0.02) 50%, rgba(0,0,0,0.02) 75%, transparent 75%, transparent);
      background-size: 40px 40px;
    }
    .trace-label { font-size: 24rpx; color: #94a3b8; font-weight: 600; z-index: 2; }
  }
  .rich-content { font-size: 26rpx; color: #64748b; line-height: 1.8; }
}

.action-bar-wrapper {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 40rpx;
  z-index: 1000;
  pointer-events: none;
  
  .action-bar {
    pointer-events: auto;
    height: 120rpx;
    background: rgba(255, 255, 255, 0.95);
    border-radius: 60rpx;
    display: flex;
    align-items: center;
    padding: 0 10rpx 0 30rpx;
    box-shadow: 0 20rpx 60rpx rgba(0,0,0,0.1);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.4);
  }
}

.left-tools {
  display: flex;
  gap: 32rpx;
  .tool-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4rpx;
    position: relative;
    text { font-size: 18rpx; color: #64748b; font-weight: 700; }
    .badge {
      position: absolute;
      top: -10rpx;
      right: -10rpx;
      background: #f43f5e;
      color: #fff;
      font-size: 16rpx;
      padding: 2rpx 10rpx;
      border-radius: 20rpx;
      z-index: 2;
    }
  }
}

.right-actions {
  flex: 1;
  display: flex;
  gap: 12rpx;
  margin-left: 40rpx;
  
  .btn-side, .btn-main {
    flex: 1;
    height: 100rpx;
    border-radius: 50rpx;
    display: grid;
    place-items: center;
    font-size: 26rpx;
    font-weight: 800;
  }
  .btn-side { background: #f1f5f9; color: #1e1b4b; }
  .btn-main { background: #1e1b4b; color: #fff; box-shadow: 0 12rpx 32rpx rgba(30, 27, 75, 0.3); }
}

.safe-area-pad { height: 140rpx; @include safe-bottom; }
</style>
