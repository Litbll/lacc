<template>
  <view class="container fade-in">
    <!-- Custom Header: More Stylized -->
    <view class="header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="header__content">
        <view class="brand-line">
          <text class="brand-main">LACC</text>
          <text class="brand-sub">低空冷链物流</text>
        </view>
        <view class="search-bar glass-light">
          <uni-icons type="search" size="16" color="#94a3b8"></uni-icons>
          <text class="placeholder">搜索济南同城鲜活直达...</text>
        </view>
      </view>
    </view>

    <!-- Enhanced Banner: Mesh Gradient Style -->
    <view class="banner-area">
      <swiper class="swiper" circular autoplay interval="5000">
        <swiper-item v-for="(item, index) in banners" :key="index">
          <view class="banner-item" :style="{ background: item.gradient }">
            <view class="mesh-pattern"></view>
            <view class="banner-text">
              <view class="tag-mini">{{ item.tag }}</view>
              <text class="title">{{ item.title }}</text>
              <text class="desc">{{ item.desc }}</text>
              <view class="btn-launch">
                <text>立即抢购</text>
                <uni-icons type="right" color="#fff" size="12"></uni-icons>
              </view>
            </view>
            <view class="uav-shadow">🛸</view>
          </view>
        </swiper-item>
      </swiper>
    </view>

    <!-- Categories: Gradients and Better Typography -->
    <view class="cate-grid">
      <view class="cate-item" v-for="c in categories" :key="c.name" @click="handleCateClick(c)">
        <view class="icon-wrapper" :style="{ background: c.gradient }">
          <text class="emoji-icon">{{ c.emoji }}</text>
        </view>
        <text class="name">{{ c.name }}</text>
      </view>
    </view>

    <!-- Promotion Section -->
    <view class="promo-section">
      <LaccCard :glass="true" margin="0" padding="false" class="promo-card">
        <view class="promo-content">
          <view class="text-side">
            <text class="p-title">新人专享</text>
            <text class="p-desc">首单免无人机快递费</text>
          </view>
          <view class="p-btn">去领券</view>
        </view>
      </LaccCard>
    </view>

    <!-- Hot Products: Expanded and Refined -->
    <view class="section-header">
      <view class="left">
        <text class="title">热门推荐</text>
        <view class="dot-active"></view>
      </view>
      <text class="more">全部商品 ></text>
    </view>

    <view class="product-grid">
      <LaccCard 
        v-for="p in products" 
        :key="p.id" 
        class="product-card" 
        :glass="true" 
        :hover="true"
        :padding="false"
      >
        <view class="product-img" :style="{ background: p.color }">
          <view class="tag-status" v-if="p.isNew">新品</view>
          <view class="delivery-badge">2H达</view>
          <text class="img-emoji">{{ p.emoji }}</text>
        </view>
        <view class="product-info">
          <text class="p-name">{{ p.name }}</text>
          <text class="p-subtitle">{{ p.subtitle }}</text>
          <view class="p-bottom">
            <view class="price-box">
              <text class="currency">¥</text>
              <text class="value">{{ p.price }}</text>
            </view>
            <view class="cart-btn" @click.stop="handleAddToCart(p)">
              <uni-icons type="plus-filled" color="#6366f1" size="24"></uni-icons>
            </view>
          </view>
        </view>
      </LaccCard>
    </view>

    <view class="load-more">—— 已经到底啦 ——</view>
    <view class="safe-area"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import LaccCard from '@/components/LaccCard.vue';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getProducts, type Product } from '@/api/product';
import { addToCart } from '@/utils/cart';

const { statusBarHeight, navHeight, safeAreaBottom } = useSystemInfo();

const loading = ref(false);
const products = ref<Product[]>([]);

const banners = [
  { 
    title: '济南空域全域覆盖', 
    desc: '低空冷链直达，锁住每一分鲜活', 
    tag: '科技赋能',
    gradient: 'linear-gradient(135deg, #6366f1, #818cf8)' 
  },
  { 
    title: '生鲜果蔬 1小时达', 
    desc: '无人机配送，告别堵车焦虑', 
    tag: '极速物流',
    gradient: 'linear-gradient(135deg, #10b981, #34d399)' 
  }
];

const categories = [
  { name: '时令鲜果', emoji: '🍎', gradient: 'linear-gradient(to bottom, #ff9a9e, #fad0c4)' },
  { name: '肉禽蛋奶', emoji: '🥩', gradient: 'linear-gradient(to bottom, #ffecd2, #fcb69f)' },
  { name: '海鲜水产', emoji: '🦞', gradient: 'linear-gradient(to bottom, #a1c4fd, #c2e9fb)' },
  { name: '基地蔬菜', emoji: '🥬', gradient: 'linear-gradient(to bottom, #84fab0, #8fd3f4)' },
  { name: '乳品烘焙', emoji: '🍞', gradient: 'linear-gradient(to bottom, #fccb90, #d57eeb)' }
];



// 加载商品数据
async function loadProducts() {
  loading.value = true;
  try {
    const data = await getProducts();
    // 为每个商品添加展示属性
    products.value = data.map((p, index) => ({
      ...p,
      color: ['#fff1f2', '#eff6ff', '#fffbeb', '#fef2f2', '#f0fdf4', '#fff7ed'][index % 6],
      emoji: ['🍎', '🐟', '🥝', '🐑', '🥗', '🍺'][index % 6],
      subtitle: p.description.substring(0, 20),
      isNew: p.sales < 100
    }));
  } catch (error) {
    console.error('Failed to load products:', error);
    uni.showToast({ title: '加载商品失败', icon: 'none' });
  } finally {
    loading.value = false;
  }
}

function handleAddToCart(product: Product) {
  addToCart(product, 1);
}

function handleCateClick(c: any) {
  uni.switchTab({ url: '/pages/category/category' });
}

onMounted(() => {
  loadProducts();
});
</script>

<style lang="scss" scoped>
.container {
  padding-bottom: 30rpx;
  background-color: $app-bg;
}

.header {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  padding: 20rpx 40rpx;
  position: sticky;
  top: 0;
  z-index: 100;
  
  &__content {
    display: flex;
    flex-direction: column;
    gap: 20rpx;
  }
}

.brand-line {
  display: flex;
  align-items: baseline;
  gap: 12rpx;
  
  .brand-main {
    font-size: 42rpx;
    font-weight: 900;
    color: #1e1b4b;
    letter-spacing: -1rpx;
    background: linear-gradient(to right, #6366f1, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .brand-sub {
    font-size: 22rpx;
    color: #64748b;
    font-weight: 600;
  }
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 16rpx;
  height: 80rpx;
  padding: 0 30rpx;
  background: #f1f5f9;
  border-radius: 40rpx;
  border: 1px solid rgba(0, 0, 0, 0.02);
  
  .placeholder {
    font-size: 26rpx;
    color: #94a3b8;
  }
}

.banner-area {
  padding: 30rpx 40rpx;
  .swiper {
    height: 340rpx;
    border-radius: 40rpx;
    overflow: hidden;
    box-shadow: 0 20rpx 50rpx rgba(99, 102, 241, 0.2);
  }
  
  .banner-item {
    height: 100%;
    position: relative;
    padding: 60rpx;
    overflow: hidden;
    
    .mesh-pattern {
      position: absolute;
      inset: 0;
      background-image: radial-gradient(circle at 2px 2px, rgba(255,255,255,0.1) 1px, transparent 0);
      background-size: 24px 24px;
    }

    .banner-text {
      position: relative;
      z-index: 2;
      color: #fff;
      
      .tag-mini {
        display: inline-block;
        padding: 4rpx 16rpx;
        background: rgba(255,255,255,0.2);
        border-radius: 8rpx;
        font-size: 18rpx;
        margin-bottom: 20rpx;
        font-weight: 700;
      }
      
      .title { font-size: 48rpx; font-weight: 900; display: block; line-height: 1.2; text-shadow: 0 4rpx 12rpx rgba(0,0,0,0.1); }
      .desc { font-size: 24rpx; margin-top: 16rpx; display: block; opacity: 0.9; }
      
      .btn-launch {
        margin-top: 30rpx;
        display: inline-flex;
        align-items: center;
        gap: 8rpx;
        padding: 12rpx 32rpx;
        background: #fff;
        color: #1e1b4b;
        border-radius: 99rpx;
        font-size: 24rpx;
        font-weight: 700;
      }
    }
    
    .uav-shadow {
      position: absolute;
      right: -20rpx;
      bottom: -20rpx;
      font-size: 240rpx;
      opacity: 0.15;
      transform: rotate(-15deg);
    }
  }
}

.cate-grid {
  display: flex;
  justify-content: space-between;
  padding: 10rpx 40rpx 30rpx;
  
  .cate-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16rpx;
    
    .icon-wrapper {
      width: 104rpx;
      height: 104rpx;
      border-radius: 36rpx;
      display: grid;
      place-items: center;
      box-shadow: 0 12rpx 24rpx rgba(0,0,0,0.06);
      border: 1px solid rgba(255,255,255,0.8);
      
      .emoji-icon { font-size: 48rpx; }
    }
    
    .name {
      font-size: 24rpx;
      font-weight: 700;
      color: #475569;
    }
  }
}

.promo-section {
  padding: 0 40rpx 40rpx;
  
  .promo-card {
    background: linear-gradient(to right, #fff, #f8fafc);
  }
  
  .promo-content {
    padding: 30rpx 40rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .p-title { font-size: 28rpx; font-weight: 800; color: #1e1b4b; display: block; }
    .p-desc { font-size: 22rpx; color: #64748b; margin-top: 4rpx; }
    
    .p-btn {
      padding: 12rpx 32rpx;
      background: #1e1b4b;
      color: #fff;
      border-radius: 99rpx;
      font-size: 22rpx;
      font-weight: 700;
    }
  }
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40rpx 30rpx;
  
  .left {
    display: flex;
    align-items: center;
    gap: 12rpx;
    .title { font-size: 34rpx; font-weight: 900; color: #1e1b4b; }
    .dot-active { width: 12rpx; height: 12rpx; background: $primary; border-radius: 6rpx; }
  }
  .more { font-size: 24rpx; color: $text-muted; font-weight: 600; }
}

.product-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0 30rpx;
  gap: 16rpx;
}

.product-card {
  overflow: hidden;
  border: none;
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.03);
}

.product-img {
  height: 280rpx;
  position: relative;
  display: grid;
  place-items: center;
  
  .img-emoji { font-size: 100rpx; }

  .tag-status {
    position: absolute;
    top: 20rpx;
    left: 20rpx;
    background: $primary;
    color: #fff;
    font-size: 18rpx;
    font-weight: 800;
    padding: 4rpx 16rpx;
    border-radius: 8rpx;
  }
  
  .delivery-badge {
    position: absolute;
    bottom: 20rpx;
    right: 20rpx;
    background: rgba(255,255,255,0.9);
    backdrop-filter: blur(4px);
    color: #1e1b4b;
    font-size: 18rpx;
    font-weight: 800;
    padding: 6rpx 12rpx;
    border-radius: 8rpx;
  }
}

.product-info {
  padding: 24rpx;
  
  .p-name {
    font-size: 28rpx;
    font-weight: 800;
    color: #1e1b4b;
    display: block;
    line-height: 1.2;
  }
  
  .p-subtitle {
    font-size: 20rpx;
    color: #94a3b8;
    margin-top: 8rpx;
    display: block;
  }
  
  .p-bottom {
    margin-top: 30rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .price-box {
    display: flex;
    align-items: baseline;
    gap: 4rpx;
    .currency { font-size: 20rpx; color: $primary; font-weight: 800; }
    .value { font-size: 38rpx; color: $primary; font-weight: 900; }
  }
}

.load-more {
  text-align: center;
  padding: 60rpx 0;
  font-size: 24rpx;
  color: #cbd5e1;
  font-weight: 600;
}

.safe-area { 
  height: 40rpx; 
  @include safe-bottom;
}
</style>
