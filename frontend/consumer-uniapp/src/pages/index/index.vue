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
            <text class="brand-main">{{ brand.title }}</text>
            <text class="brand-sub">{{ brand.subtitle }}</text>
          </view>
        </view>
      <view class="search-bar glass-light">
        <uni-icons type="search" size="18" color="#94a3b8"></uni-icons>
        <input class="search-input" placeholder="鎼滅储鍏ㄧ悆椴滃懗锛屼綆绌虹洿閫?.." placeholder-style="color: #94a3b8; font-size: 26rpx;" />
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
              <view class="action-btn pressable">
                <text>绔嬪嵆閫夎喘</text>
                <view class="arrow-circle">
                  <uni-icons type="right" color="#6366f1" size="12"></uni-icons>
                </view>
              </view>
            </view>
            <view class="floating-uav">馃浉</view>
          </view>
        </swiper-item>
      </swiper>
    </view>


    <!-- Campaigns -->
    <view v-if="campaigns.length" class="campaign-section">
      <view class="section-title-box">
        <view class="title-left">
          <view class="accent-line"></view>
          <text class="title">活动推荐</text>
        </view>
      </view>
      <view class="campaign-list">
        <view v-for="c in campaigns" :key="c.id" class="campaign-card">
          <view class="campaign-main">
            <text class="campaign-name">{{ c.name }}</text>
            <text class="campaign-desc">{{ c.description || '暂无描述' }}</text>
          </view>
          <text class="campaign-time">{{ formatCampaignTime(c) }}</text>
        </view>
      </view>
    </view>

    <!-- Categories: Premium Rounded Cards -->
    <view class="cate-container">
      <scroll-view class="cate-scroll" scroll-x shows-horizontal-scroll-indicator="false">
        <view class="cate-list">
          <view class="cate-card pressable" v-for="c in categories" :key="c.code" @click="handleCateClick(c)">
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
        <text class="title">浠婃棩鎺ㄨ崘</text>
      </view>
      <text class="more-link pressable" @click="goToAll">鏌ョ湅鍏ㄩ儴</text>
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
            <view class="badge-new" v-if="p.isNew">鏂板搧</view>
            <view class="time-tag">{{ homeDecor.time_tag }}</view>
          </view>
          <view class="card-info">
            <text class="name">{{ p.name }}</text>
            <text class="subtitle">{{ p.subtitle }}</text>
            <view class="price-row">
              <view class="price-val">
                <text class="unit">楼</text>
                <text class="num">{{ p.price }}</text>
              </view>
              <image class="add-cart-icon" src="/static/icons/add_shopping_carts.png" mode="aspectFit" @click.stop="handleAddToCart(p)"></image>
            </view>
          </view>
        </LaccCard>
      </view>
    </view>

    <view class="footer-status">
      <view class="dot"></view>
      <text>涓烘偍鐢勯€夊叏鐞冩簮澶村ソ璐?/text>
    </view>
    <view class="safe-area"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import LaccCard from '@/components/LaccCard.vue';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getAppConfig, type AppConfig } from '@/api/app-config';
import { getCategories, getProducts, type Product, type ProductCategory } from '@/api/product';
import { getCampaigns, type MarketingCampaign } from '@/api/marketing';
import { addToCart } from '@/utils/cart';

const { statusBarHeight } = useSystemInfo();

const loading = ref(false);
const products = ref<Product[]>([]);
const campaigns = ref<MarketingCampaign[]>([]);

const appConfig = ref<AppConfig | null>(null);
const brand = ref({ title: 'LACC', subtitle: '' });
const banners = ref<AppConfig['home']['banners']>([]);
const categoryStyleMap = ref<Record<string, { emoji: string; gradient: string }>>({});
const fallbackStyles = ref<Array<{ emoji: string; gradient: string }>>([]);
const homeDecor = ref<AppConfig['home']['product_decor']>({
  colors: [],
  emojis: [],
  new_limit: 0,
  subtitle_max: 15,
  time_tag: '',
});

const categories = ref<Array<ProductCategory & { emoji: string; gradient: string }>>([]);



async function loadConfig() {
  try {
    const config = await getAppConfig();
    appConfig.value = config;
    brand.value = config.home?.brand || brand.value;
    banners.value = config.home?.banners || [];
    categoryStyleMap.value = config.home?.category_styles || {};
    fallbackStyles.value = config.home?.category_fallbacks || [];
    homeDecor.value = config.home?.product_decor || homeDecor.value;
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
        { emoji: '📦', gradient: 'linear-gradient(135deg, #e2e8f0, #cbd5e1)' };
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
    const decor = homeDecor.value;
    const colors = decor.colors?.length ? decor.colors : ['#f8fafc', '#f1f5f9'];
    const emojis = decor.emojis?.length ? decor.emojis : ['📦'];
    const subtitleMax = decor.subtitle_max ?? 15;
    const newLimit = decor.new_limit ?? 0;
    products.value = data.map((p, index) => ({
      ...p,
      color: colors[index % colors.length],
      emoji: emojis[index % emojis.length],
      subtitle: p.description.length > subtitleMax ? p.description.substring(0, subtitleMax) + '...' : p.description,
      isNew: index < newLimit,
    }));
  } catch (error) {
    console.error('Failed to load products:', error);
  } finally {
    loading.value = false;
  }
}

async function loadCampaigns() {
  try {
    const data = await getCampaigns();
    campaigns.value = data;
  } catch (error) {
    console.error('Failed to load campaigns:', error);
  }
}

function formatCampaignTime(campaign: MarketingCampaign) {
  const fmt = (value?: string | null) => {
    if (!value) return '';
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return value;
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return `${mm}.${dd}`;
  };
  if (campaign.start_at || campaign.end_at) {
    return `${fmt(campaign.start_at)} - ${fmt(campaign.end_at)}`;
  }
  return '活动进行中';
}


function handleAddToCart(product: Product) {
  addToCart(product, 1);
  uni.showToast({ title: '宸插姞鍏ヨ喘鐗╄溅', icon: 'none' });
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

onMounted(async () => {
  await loadConfig();
  await loadCategories();
  await loadProducts();
  await loadCampaigns();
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
  background: rgba(248, 250, 252, 0.85);
  backdrop-filter: blur(14px) saturate(160%);
  padding: 20rpx 40rpx;
  border-bottom: 1px solid rgba(2, 6, 23, 0.04);
  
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


.campaign-section {
  padding: 0 40rpx 20rpx;
}

.campaign-list {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.campaign-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 12rpx 24rpx rgba(15, 23, 42, 0.06);
}

.campaign-name {
  font-size: 30rpx;
  font-weight: 800;
  color: #0f172a;
}

.campaign-desc {
  display: block;
  margin-top: 6rpx;
  font-size: 22rpx;
  color: #94a3b8;
}

.campaign-time {
  font-size: 22rpx;
  font-weight: 700;
  color: #6366f1;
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
      .unit { font-size: 24rpx; color: #6366f1; font-weight: 600; }
      .num { font-size: 40rpx; color: #6366f1; font-weight: 700; margin-left: 4rpx; }
    }
    
    .add-cart-icon {
      width: 56rpx;
      height: 56rpx;
      transition: transform 0.2s ease;
      &:active { transform: scale(0.9); }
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

