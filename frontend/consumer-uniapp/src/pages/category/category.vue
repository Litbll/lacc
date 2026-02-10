<template>
  <view class="container fade-in">
    <!-- Top Search: Consistent with Home -->
    <view class="search-header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="header-inner">
        <view class="search-bar glass-light">
          <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
          <input class="search-input" placeholder="搜索济南同城鲜活..." placeholder-style="color: #94a3b8; font-size: 26rpx;" />
        </view>
        <view class="cart-icon-box" @click="goToCart">
          <uni-icons type="cart-filled" size="24" color="#6366f1"></uni-icons>
        </view>
      </view>
    </view>

    <view class="content-body">
      <!-- Sidebar: Specialized Navigation -->
      <view class="sidebar-wrapper">
        <scroll-view class="sidebar" scroll-y shows-vertical-scroll-indicator="false">
          <view 
            v-for="(item, index) in categories" 
            :key="item.code"
            class="sidebar-item pressable"
            :class="{ active: activeIndex === index }"
            @click="handleCategoryClick(index)"
          >
            <view class="indicator" v-if="activeIndex === index"></view>
            <view class="icon-circle" :style="{ background: activeIndex === index ? item.gradient : '#f1f5f9' }">
              <text class="emoji">{{ item.emoji }}</text>
            </view>
            <text class="label">{{ item.name }}</text>
          </view>
          <view class="safe-bottom-pad"></view>
        </scroll-view>
      </view>

      <!-- Main Content: Refined List -->
      <scroll-view class="main-content" scroll-y shows-vertical-scroll-indicator="false">
        <view class="category-hero" :style="{ background: currentCategory?.gradient || defaultGradient }">
          <view class="hero-mesh"></view>
          <view class="hero-text">
            <text class="hero-title">{{ currentCategory?.name }}</text>
            <text class="hero-subtitle">甄选全球源头 · 鲜活直送</text>
          </view>
          <view class="hero-uav">🛸</view>
        </view>

        <view class="product-list">
          <view 
            v-for="(p, index) in products" 
            :key="p.id" 
            class="product-row fade-in pressable"
            :style="{ animationDelay: (index * 0.05) + 's' }"
            @click="goToDetail(p)"
          >
            <view class="product-img-box" :style="{ background: p.color }">
              <image v-if="p.image_url" class="img" :src="p.image_url" mode="aspectFill"></image>
              <text v-else class="emoji">{{ p.emoji }}</text>
              <view class="mini-tag" v-if="p.isNew">新品</view>
            </view>
            <view class="product-details">
              <view class="top-info">
                <text class="name">{{ p.name }}</text>
                <text class="desc">{{ p.description }}</text>
              </view>
              <view class="bottom-info">
                <view class="price-group">
                  <text class="unit">¥</text>
                  <text class="val">{{ p.price }}</text>
                </view>
                <view class="add-btn-mini pressable" @click.stop="handleAddToCart(p)">
                  <uni-icons type="plus" color="#6366f1" size="14"></uni-icons>
                </view>
              </view>
            </view>
          </view>
          
          <view class="status-footer">
            <text v-if="loading" class="loading-text">正在为您寻觅鲜货...</text>
            <text v-else-if="products.length === 0" class="empty-text">该分类暂无商品</text>
            <text v-else class="end-text">—— LACC 济南冷链保障 ——</text>
          </view>
          <view class="safe-padding"></view>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue';
import { getAppConfig, type AppConfig } from '@/api/app-config';
import { getCategories, getProducts, type Product, type ProductCategory } from '@/api/product';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { addToCart } from '@/utils/cart';

const { statusBarHeight } = useSystemInfo();

const activeIndex = ref(0);
const loading = ref(false);
const products = ref<Product[]>([]);
const categories = ref<Array<ProductCategory & { emoji: string; gradient: string }>>([]);
const defaultGradient = ref('linear-gradient(135deg, #6366f1, #818cf8)');
const categoryStyleMap = ref<Record<string, { emoji: string; gradient: string }>>({});
const fallbackStyles = ref<Array<{ emoji: string; gradient: string }>>([]);
const categoryDecor = ref<AppConfig['category']['product_decor']>({
  colors: [],
  emojis: [],
  new_limit: 0,
});

const currentCategory = computed(() => categories.value[activeIndex.value]);

async function loadConfig() {
  try {
    const config = await getAppConfig();
    categoryStyleMap.value = config.home?.category_styles || {};
    fallbackStyles.value = config.home?.category_fallbacks || [];
    defaultGradient.value = config.category?.default_gradient || defaultGradient.value;
    categoryDecor.value = config.category?.product_decor || categoryDecor.value;
  } catch (error) {
    console.error('Failed to load app config:', error);
  }
}

async function loadCategories() {
  try {
    const data = await getCategories();
    const styleMap = categoryStyleMap.value || {};
    const fallbacks = fallbackStyles.value || [];
    categories.value = data.map((c, index) => {
      const style =
        styleMap[c.code] ||
        fallbacks[index % Math.max(1, fallbacks.length)] ||
        { emoji: '📦', gradient: defaultGradient.value };
      return { ...c, ...style };
    });
    const savedCode = uni.getStorageSync('selectedCategoryCode');
    const savedIndex = categories.value.findIndex((item) => item.code === savedCode);
    if (savedIndex >= 0) {
      activeIndex.value = savedIndex;
    }
  } catch (error) {
    console.error('Failed to load categories:', error);
  }
}

async function loadProductsForActive() {
  if (!currentCategory.value?.code) return;
  loading.value = true;
  products.value = [];
  try {
    const data = await getProducts({ category: currentCategory.value.code });
    const decor = categoryDecor.value;
    const colors = decor.colors?.length ? decor.colors : ['#f8fafc', '#f1f5f9'];
    const emojis = decor.emojis?.length ? decor.emojis : ['📦'];
    const newLimit = decor.new_limit ?? 0;
    products.value = data.map((p, index) => ({
      ...p,
      color: colors[index % colors.length],
      emoji: emojis[index % emojis.length],
      isNew: index < newLimit,
    }));
  } catch (error) {
    console.error('Failed to load products:', error);
  } finally {
    loading.value = false;
  }
}

function handleCategoryClick(index: number) {
  activeIndex.value = index;
  const code = categories.value[index]?.code;
  if (code) {
    uni.setStorageSync('selectedCategoryCode', code);
  }
}

function handleAddToCart(p: Product) {
  addToCart(p, 1);
  uni.showToast({ title: '已加入', icon: 'none' });
}

function goToDetail(p: Product) {
  uni.navigateTo({ url: `/pages/goods/detail?id=${p.id}` });
}

function goToCart() {
  uni.switchTab({ url: '/pages/cart/cart' });
}

watch(activeIndex, () => {
  loadProductsForActive();
});

onMounted(async () => {
  await loadConfig();
  await loadCategories();
  loadProductsForActive();
});
</script>

<style lang="scss" scoped>
.container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #f8fafc;
}

.search-header {
  padding: 20rpx 40rpx;
  background: rgba(248, 250, 252, 0.85);
  border-bottom: 1px solid rgba(2, 6, 23, 0.04);
  backdrop-filter: blur(14px) saturate(160%);
  
  .header-inner {
    display: flex;
    align-items: center;
    gap: 24rpx;
  }
}

.search-bar {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16rpx;
  height: 80rpx;
  padding: 0 32rpx;
  background: #f1f5f9;
  border-radius: 40rpx;
  
  .search-input { flex: 1; font-size: 26rpx; color: #1e1b4b; }
}

.cart-icon-box {
  width: 80rpx;
  height: 80rpx;
  background: #eef2ff;
  border-radius: 40rpx;
  display: grid;
  place-items: center;
}

.content-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar-wrapper {
  width: 180rpx;
  background: #f8fafc;
  border-right: 1px solid rgba(0,0,0,0.02);
}

.sidebar {
  height: 100%;
  .sidebar-item {
    padding: 30rpx 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12rpx;
    position: relative;
    transition: all 0.25s;

    .icon-circle {
      width: 88rpx;
      height: 88rpx;
      border-radius: 32rpx;
      display: grid;
      place-items: center;
      transition: all 0.3s;
      .emoji { font-size: 40rpx; transition: all 0.3s; }
    }

    .label { font-size: 24rpx; color: #94a3b8; font-weight: 700; transition: all 0.3s; }

    &.active {
      background: #fff;
      .icon-circle { transform: scale(1.1); box-shadow: 0 12rpx 24rpx rgba(0,0,0,0.05); }
      .label { color: #1e1b4b; font-weight: 900; }
      .indicator {
        position: absolute;
        left: 0;
        top: 25%;
        bottom: 25%;
        width: 8rpx;
        background: #6366f1;
        border-radius: 0 4rpx 4rpx 0;
      }
    }
  }
}

.main-content {
  flex: 1;
  padding: 32rpx;
}

.category-hero {
  height: 200rpx;
  border-radius: 40rpx;
  padding: 40rpx;
  color: #fff;
  position: relative;
  overflow: hidden;
  margin-bottom: 40rpx;
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.05);

  .hero-mesh {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(circle at 1px 1px, rgba(255,255,255,0.1) 1px, transparent 0);
    background-size: 16px 16px;
  }

  .hero-text {
    position: relative;
    z-index: 2;
    .hero-title { font-size: 44rpx; font-weight: 900; display: block; }
    .hero-subtitle { font-size: 20rpx; opacity: 0.8; margin-top: 10rpx; display: block; font-weight: 600; }
  }

  .hero-uav {
    position: absolute;
    right: 10rpx;
    bottom: -10rpx;
    font-size: 140rpx;
    opacity: 0.2;
    transform: rotate(-10deg);
  }
}

.product-row {
  display: flex;
  gap: 28rpx;
  margin-bottom: 48rpx;
  align-items: center;
  
  .product-img-box {
    width: 170rpx;
    height: 170rpx;
    border-radius: 32rpx;
    flex-shrink: 0;
    display: grid;
    place-items: center;
    position: relative;
    overflow: hidden;
    
    .img { width: 100%; height: 100%; }
    .emoji { font-size: 84rpx; }
    .mini-tag {
      position: absolute;
      top: 12rpx;
      left: 12rpx;
      background: #6366f1;
      color: #fff;
      font-size: 14rpx;
      padding: 2rpx 10rpx;
      border-radius: 6rpx;
      font-weight: 800;
    }
  }

  .product-details {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 140rpx;

    .name { font-size: 30rpx; font-weight: 900; color: #1e1b4b; display: block; }
    .desc { font-size: 22rpx; color: #94a3b8; margin-top: 6rpx; display: block; font-weight: 500; }
    
    .bottom-info {
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      .price-group {
        display: flex;
        align-items: baseline;
        gap: 4rpx;
        .unit { font-size: 24rpx; color: #6366f1; font-weight: 700; }
        .val { font-size: 38rpx; color: #6366f1; font-weight: 900; }
      }

      .add-btn-mini {
        width: 56rpx;
        height: 56rpx;
        background: #f1f5f9;
        border-radius: 16rpx;
        display: grid;
        place-items: center;
      }
    }
  }
}

.status-footer {
  padding: 60rpx 0;
  text-align: center;
  .loading-text, .empty-text, .end-text {
    font-size: 22rpx;
    color: #cbd5e1;
    font-weight: 600;
  }
}

.safe-bottom-pad { height: 100rpx; @include safe-bottom; }
.safe-padding { height: 40rpx; @include safe-bottom; }

.fade-in {
  animation: fadeIn 0.4s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10rpx); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
