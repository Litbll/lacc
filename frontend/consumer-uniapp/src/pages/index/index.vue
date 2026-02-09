<template>
  <view class="container fade-in">
    <!-- Custom Header: More Stylized and Responsive -->
    <view class="header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="header__content">
        <view class="brand-line">
          <view class="logo-box">
            <uni-icons type="paperplane-filled" size="24" color="#6366f1"></uni-icons>
          </view>
          <view class="text-group">
            <text class="brand-main">LACC</text>
            <text class="brand-sub">济南同城 · 鲜活直达</text>
          </view>
        </view>
        <view class="search-bar glass-light">
          <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
          <input class="search-input" placeholder="搜索全球鲜味，低空直送..." placeholder-style="color: #94a3b8; font-size: 26rpx;" />
        </view>
      </view>
    </view>

    <!-- Enhanced Banner: Dynamic Mesh Gradient -->
    <view class="banner-area">
      <swiper class="swiper" circular autoplay interval="6000" indicator-dots indicator-active-color="#fff">
        <swiper-item v-for="(item, index) in banners" :key="index">
          <view class="banner-item" :style="{ background: item.gradient }">
            <view class="overlay-mesh"></view>
            <view class="banner-content">
              <view class="glass-tag">{{ item.tag }}</view>
              <view class="title-group">
                <text class="title">{{ item.title }}</text>
                <text class="desc">{{ item.desc }}</text>
              </view>
              <view class="action-btn">
                <text>探索鲜活</text>
                <view class="arrow-circle">
                  <uni-icons type="right" color="#6366f1" size="12"></uni-icons>
                </view>
              </view>
            </view>
            <view class="floating-uav">🛸</view>
          </view>
        </swiper-item>
      </swiper>
    </view>

    <!-- Categories: Premium Rounded Cards -->
    <view class="cate-container">
      <scroll-view class="cate-scroll" scroll-x shows-horizontal-scroll-indicator="false">
        <view class="cate-list">
          <view class="cate-card" v-for="c in categories" :key="c.code" @click="handleCateClick(c)">
            <view class="icon-box" :style="{ background: c.gradient }">
              <text class="emoji">{{ c.emoji }}</text>
            </view>
            <text class="label">{{ c.name }}</text>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- Hot Products: Modern Grid -->
    <view class="section-title-box">
      <view class="title-left">
        <view class="accent-line"></view>
        <text class="title">今日推荐</text>
      </view>
      <text class="more-link" @click="goToAll">查看全部</text>
    </view>

    <view class="product-grid">
      <view 
        v-for="p in products" 
        :key="p.id" 
        class="card-wrapper"
        @click="goToDetail(p)"
      >
        <LaccCard 
          class="product-card" 
          :glass="true" 
          :hover="true"
          :padding="false"
        >
          <view class="img-container" :style="{ background: p.color }">
            <image v-if="p.image_url" class="main-img" :src="p.image_url" mode="aspectFill"></image>
            <text v-else class="emoji-placeholder">{{ p.emoji }}</text>
            <view class="badge-new" v-if="p.isNew">NEW</view>
            <view class="time-tag">30MIN ⚡</view>
          </view>
          <view class="card-info">
            <text class="name">{{ p.name }}</text>
            <text class="subtitle">{{ p.subtitle }}</text>
            <view class="price-row">
              <view class="price-val">
                <text class="unit">¥</text>
                <text class="num">{{ p.price }}</text>
              </view>
              <view class="add-cart" @click.stop="handleAddToCart(p)">
                <uni-icons type="plus" color="#fff" size="16"></uni-icons>
              </view>
            </view>
          </view>
        </LaccCard>
      </view>
    </view>

    <view class="footer-status">
      <view class="dot"></view>
      <text>为您甄选全球源头好货</text>
    </view>
    <view class="safe-area"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import LaccCard from '@/components/LaccCard.vue';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getCategories, getProducts, type Product, type ProductCategory } from '@/api/product';
import { addToCart } from '@/utils/cart';

const { statusBarHeight } = useSystemInfo();

const loading = ref(false);
const products = ref<Product[]>([]);

const banners = [
  { 
    title: '济南空域全域覆盖', 
    desc: '低空直达，锁住每一分鲜活', 
    tag: '科技赋能',
    gradient: 'linear-gradient(135deg, #4f46e5, #818cf8)' 
  },
  { 
    title: '海鲜生鲜 1小时达', 
    desc: '无人机配送，告别堵车焦虑', 
    tag: '快如闪电',
    gradient: 'linear-gradient(135deg, #059669, #34d399)' 
  }
];

const categories = ref<Array<ProductCategory & { emoji: string; gradient: string }>>([]);

const categoryStyles: Record<string, { emoji: string; gradient: string }> = {
  fruit: { emoji: '🍎', gradient: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)' },
  seafood: { emoji: '🦞', gradient: 'linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)' },
  dairy: { emoji: '🥛', gradient: 'linear-gradient(135deg, #fccb90 0%, #d57eeb 100%)' },
  meat: { emoji: '🥩', gradient: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)' },
};

const fallbackStyles = [
  { emoji: '🥗', gradient: 'linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%)' },
  { emoji: '🥐', gradient: 'linear-gradient(135deg, #ffd3a5 0%, #fd6585 100%)' },
];

async function loadCategories() {
  try {
    const data = await getCategories();
    categories.value = data.map((c, index) => {
      const style = categoryStyles[c.code] || fallbackStyles[index % fallbackStyles.length];
      return { ...c, ...style };
    });
  } catch (error) {
    console.error('Failed to load categories:', error);
  }
}

async function loadProducts() {
  loading.value = true;
  try {
    const data = await getProducts();
    products.value = data.map((p, index) => ({
      ...p,
      color: ['#f8fafc', '#f1f5f9', '#f8fafc', '#f1f5f9'][index % 4],
      emoji: ['🍒', '🦀', '🐟', '🥛', '🧀', '🥩'][index % 6],
      subtitle: p.description.length > 15 ? p.description.substring(0, 15) + '...' : p.description,
      isNew: index < 2
    }));
  } catch (error) {
    console.error('Failed to load products:', error);
  } finally {
    loading.value = false;
  }
}

function handleAddToCart(product: Product) {
  addToCart(product, 1);
  uni.showToast({ title: '已加入购物车', icon: 'none' });
}

function handleCateClick(c: any) {
  uni.setStorageSync('selectedCategoryCode', c.code);
  uni.switchTab({ url: '/pages/category/category' });
}

function goToDetail(p: Product) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${p.id}` });
}

function goToAll() {
  uni.switchTab({ url: '/pages/category/category' });
}

onMounted(() => {
  loadCategories();
  loadProducts();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
  padding-bottom: 60rpx;
}

.header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  padding: 20rpx 40rpx;
  border-bottom: 1px solid rgba(0, 0, 0, 0.03);
  
  &__content {
    display: flex;
    flex-direction: column;
    gap: 24rpx;
  }
}

.brand-line {
  display: flex;
  align-items: center;
  gap: 20rpx;
  
  .logo-box {
    width: 72rpx;
    height: 72rpx;
    background: #e0e7ff;
    border-radius: 20rpx;
    display: grid;
    place-items: center;
  }
  
  .text-group {
    display: flex;
    flex-direction: column;
    .brand-main {
      font-size: 40rpx;
      font-weight: 900;
      color: #1e1b4b;
      line-height: 1;
      letter-spacing: 1px;
    }
    .brand-sub {
      font-size: 20rpx;
      color: #64748b;
      font-weight: 600;
      margin-top: 4rpx;
    }
  }
}

.search-bar {
  display: flex;
  align-items: center;
  gap: 20rpx;
  height: 84rpx;
  padding: 0 32rpx;
  background: #f1f5f9;
  border-radius: 42rpx;
  
  .search-input {
    flex: 1;
    font-size: 26rpx;
    color: #1e1b4b;
  }
}

.banner-area {
  padding: 30rpx 40rpx;
  .swiper {
    height: 380rpx;
    border-radius: 48rpx;
    overflow: hidden;
    box-shadow: 0 30rpx 60rpx rgba(99, 102, 241, 0.15);
  }
  
  .banner-item {
    height: 100%;
    position: relative;
    padding: 60rpx;
    display: flex;
    align-items: center;
    
    .overlay-mesh {
      position: absolute;
      inset: 0;
      background-image: radial-gradient(circle at 2px 2px, rgba(255,255,255,0.15) 1px, transparent 0);
      background-size: 32px 32px;
    }

    .banner-content {
      position: relative;
      z-index: 2;
      color: #fff;
      
      .glass-tag {
        display: inline-block;
        padding: 6rpx 20rpx;
        background: rgba(255,255,255,0.25);
        backdrop-filter: blur(4px);
        border-radius: 12rpx;
        font-size: 20rpx;
        font-weight: 800;
        margin-bottom: 24rpx;
        border: 1px solid rgba(255,255,255,0.1);
      }
      
      .title { font-size: 52rpx; font-weight: 900; display: block; line-height: 1.1; }
      .desc { font-size: 24rpx; margin-top: 16rpx; display: block; opacity: 0.9; }
      
      .action-btn {
        margin-top: 40rpx;
        display: inline-flex;
        align-items: center;
        gap: 16rpx;
        padding: 10rpx 10rpx 10rpx 32rpx;
        background: #fff;
        color: #1e1b4b;
        border-radius: 99rpx;
        font-size: 24rpx;
        font-weight: 800;
        
        .arrow-circle {
          width: 44rpx;
          height: 44rpx;
          background: #f1f5f9;
          border-radius: 22rpx;
          display: grid;
          place-items: center;
        }
      }
    }
    
    .floating-uav {
      position: absolute;
      right: 20rpx;
      bottom: 20rpx;
      font-size: 180rpx;
      opacity: 0.2;
      transform: rotate(-10deg);
      filter: blur(1px);
    }
  }
}

.cate-container {
  padding: 20rpx 0 40rpx;
  .cate-scroll {
    white-space: nowrap;
    padding: 0 40rpx;
  }
  .cate-list {
    display: inline-flex;
    gap: 32rpx;
  }
  .cate-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16rpx;
    
    .icon-box {
      width: 120rpx;
      height: 120rpx;
      border-radius: 44rpx;
      display: grid;
      place-items: center;
      box-shadow: 0 16rpx 32rpx rgba(0,0,0,0.05);
      border: 4rpx solid #fff;
      .emoji { font-size: 56rpx; }
    }
    
    .label {
      font-size: 24rpx;
      font-weight: 700;
      color: #334155;
    }
  }
}

.section-title-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 44rpx 32rpx;
  
  .title-left {
    display: flex;
    align-items: center;
    gap: 16rpx;
    .accent-line { width: 8rpx; height: 32rpx; background: #6366f1; border-radius: 4rpx; }
    .title { font-size: 36rpx; font-weight: 900; color: #0f172a; }
  }
  .more-link { font-size: 24rpx; color: #64748b; font-weight: 600; }
}

.product-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0 32rpx;
  gap: 24rpx;
}

.card-wrapper {
  perspective: 1000px;
}

.product-card {
  border-radius: 40rpx;
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  
  &:active { transform: scale(0.96); }
}

.img-container {
  height: 320rpx;
  position: relative;
  display: grid;
  place-items: center;
  
  .main-img { width: 100%; height: 100%; }
  .emoji-placeholder { font-size: 110rpx; }
  
  .badge-new {
    position: absolute;
    top: 24rpx;
    left: 24rpx;
    padding: 4rpx 16rpx;
    background: #6366f1;
    color: #fff;
    font-size: 18rpx;
    font-weight: 900;
    border-radius: 10rpx;
  }
  
  .time-tag {
    position: absolute;
    bottom: 24rpx;
    right: 24rpx;
    padding: 6rpx 16rpx;
    background: rgba(255,255,255,0.9);
    backdrop-filter: blur(4px);
    border-radius: 30rpx;
    font-size: 18rpx;
    font-weight: 800;
    color: #1e1b4b;
  }
}

.card-info {
  padding: 24rpx;
  
  .name { font-size: 30rpx; font-weight: 900; color: #1e1b4b; display: block; }
  .subtitle { font-size: 22rpx; color: #94a3b8; display: block; margin-top: 8rpx; }
  
  .price-row {
    margin-top: 32rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .price-val {
      .unit { font-size: 24rpx; color: #6366f1; font-weight: 800; }
      .num { font-size: 44rpx; color: #6366f1; font-weight: 900; margin-left: 4rpx; }
    }
    
    .add-cart {
      width: 64rpx;
      height: 64rpx;
      background: #6366f1;
      border-radius: 20rpx;
      display: grid;
      place-items: center;
      box-shadow: 0 8rpx 20rpx rgba(99, 102, 241, 0.3);
    }
  }
}

.footer-status {
  padding: 80rpx 0 40rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20rpx;
  
  .dot { width: 10rpx; height: 10rpx; background: #cbd5e1; border-radius: 5rpx; }
  text { font-size: 22rpx; color: #94a3b8; font-weight: 600; letter-spacing: 2rpx; }
}

.safe-area { @include safe-bottom; height: 40rpx; }
</style>
