<template>
  <view class="home-page lg-page">
    <!-- 0. Dynamic Mesh Background -->
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>

    <!-- Immersive Nav Bar (Transparent) -->
    <view class="nav-bar lg-nav-bar" :style="{ paddingTop: statusBarHeight + 'px', opacity: navOpacity }">
      <view class="nav-content">
        <image src="/static/logo.png" mode="aspectFit" class="nav-logo" />
        <!-- Search Pill -->
        <view class="search-pill lg-input" @tap="goSearch">
          <text class="search-icon">🔍</text>
          <text class="search-text">搜索新鲜好物...</text>
        </view>
      </view>
    </view>

    <scroll-view
      scroll-y
      class="home-scroll"
      @scroll="onScroll"
      @scrolltolower="loadMore"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
      show-scrollbar="false"
    >
      <!-- 1. Immersive Banner Area -->
      <view class="banner-area">
        <swiper class="main-swiper" autoplay circular interval="5000" duration="800">
          <swiper-item v-for="(item, index) in campaigns" :key="index">
            <image :src="item.image || '/static/placeholder.png'" mode="aspectFill" class="banner-img" />
          </swiper-item>
        </swiper>
        <!-- Gradient Overlay for smooth transition -->
        <view class="banner-gradient"></view>
      </view>

      <!-- 3. Fluid Service Island -->
      <view class="service-island-section">
        <view class="service-island">
          <!-- Main: Immediate Delivery -->
          <view class="island-item hero-island lg-card" @tap="goCategory('')">
            <view class="island-content">
              <text class="island-title">立即下单</text>
              <text class="island-desc">全城搜寻 · 极速送达</text>
              <view class="island-icon-3d">🚁</view>
            </view>
            <view class="island-light"></view>
          </view>
          
          <view class="island-col-right">
            <!-- Right Top: Flight Tracking -->
            <view class="island-item sub-island tracking lg-card" @tap="goOrders">
              <view class="island-content">
                <text class="island-title">配送追踪</text>
                <text class="island-desc">实时查看进度</text>
                <view class="island-icon-small">📡</view>
              </view>
            </view>
            <!-- Right Bottom: Promotional Products -->
            <view class="island-item sub-island promo lg-card" @tap="goCategory('promotion')">
              <view class="island-content">
                <text class="island-title">促销商品</text>
                <text class="island-desc">折扣好物 · 每日专享</text>
                <view class="island-icon-small">🏷️</view>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- 4. Promo Section (Organic Blend) -->
      <view class="promo-section" v-if="!userStore.isLoggedIn || hasCoupons">
        <view class="promo-pill lg-card-vibrant lg-card">
          <view class="promo-left">
            <text class="p-big">9.9</text>
            <text class="p-unit">元</text>
          </view>
          <view class="promo-center">
            <text class="p-act">新人专享礼包</text>
            <text class="p-sub">三张饮品券，首单立享</text>
          </view>
          <view class="promo-btn lg-btn lg-btn-sm lg-btn-primary" @tap="goCoupons">立即领取</view>
        </view>
      </view>

      <!-- 5. Product Gallery (Soft Glass) -->
      <view class="gallery-section">
        <view class="section-head">
          <text class="sec-title">猜你喜欢</text>
          <view class="sec-tabs">
            <text class="st-item active">甄选</text>
            <text class="st-item">热销</text>
            <text class="st-item">上新</text>
          </view>
        </view>

        <view class="product-gallery">
          <view class="gallery-item lg-card" v-for="p in allProducts" :key="p.id" @tap="goProduct(p.id)">
            <view class="item-img-box horizontal">
              <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="item-img" />
              <view class="item-tag lg-tag lg-tag-blue" v-if="p.cold_chain_type">
                {{ p.cold_chain_type === 'cold' ? '❄️ 冷藏' : '🧊 冷冻' }}
              </view>
              <!-- Sold Out Overlay -->
              <view class="item-soldout" v-if="p.stock <= 0">
                <text class="soldout-text">已售罄</text>
              </view>
            </view>
            <view class="item-info">
              <text class="item-name">{{ p.name }}</text>
              <view class="item-stats">
                 <text class="item-sales">总销量 {{ p.sales || 0 }}</text>
              </view>
              <view class="item-bottom">
                 <text class="item-price">¥ <text class="price-num">{{ p.price }}</text></text>
                 <view class="add-btn lg-add-btn" v-if="p.stock > 0" @tap.stop="quickAdd(p)">+</view>
                 <view class="add-btn disabled" v-else>∅</view>
              </view>
            </view>
          </view>
        </view>
        
        <view class="loading-more" v-if="loading">
          <text>正在加载新鲜好物...</text>
        </view>
      </view>

      <view class="safe-area-blank"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()
const statusBarHeight = ref(44)

// Data
const campaigns = ref<any[]>([])
const allProducts = ref<any[]>([])
const hasCoupons = ref(false)
const loading = ref(false)
const refreshing = ref(false)
const noMore = ref(false)
const currentSort = ref('')
const offset = ref(0)
const limit = 10
const navOpacity = ref(0) // Control nav bar transparency

uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

// Scroll Handler for Nav Bar Opacity
function onScroll(e: any) {
  const scrollTop = e.detail.scrollTop
  // Fade in nav bar as user scrolls past banner
  let opacity = scrollTop / 100
  if (opacity > 1) opacity = 1
  navOpacity.value = opacity
}

async function loadData() {
  if (loading.value) return
  loading.value = true
  try {
    const prodRes: any = await request({ 
      url: `/products/list?limit=${limit}&offset=0${currentSort.value ? '&sort=' + currentSort.value : ''}`, 
      showError: false 
    })
    allProducts.value = prodRes?.data || []
    offset.value = allProducts.value.length
    noMore.value = allProducts.value.length < limit

    // Use the 5 new promotional posters
    campaigns.value = [
      { id: 1, image: '/static/banner1.png' },
      { id: 2, image: '/static/banner2.png' },
      { id: 3, image: '/static/banner3.png' },
      { id: 4, image: '/static/banner4.png' },
      { id: 5, image: '/static/banner5.png' }
    ]

    if (userStore.isLoggedIn) {
      try {
        const cRes: any = await request({ url: '/coupons/available', showError: false })
        hasCoupons.value = ((cRes as any)?.data || []).length > 0
        // Refresh user info to get username/points
        userStore.fetchUserInfo()
      } catch { hasCoupons.value = false }
    }
  } catch (err: any) {
    console.error('Load Error:', err)
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

async function loadMore() {
  if (noMore.value || loading.value) return
  loading.value = true
  try {
    const res: any = await request({
      url: `/products/list?limit=${limit}&offset=${offset.value}${currentSort.value ? '&sort=' + currentSort.value : ''}`,
      showError: false,
    })
    const newItems = res?.data || []
    allProducts.value.push(...newItems)
    offset.value += newItems.length
    if (newItems.length < limit) noMore.value = true
  } catch {
  } finally {
    loading.value = false
  }
}

function onRefresh() {
  refreshing.value = true
  offset.value = 0
  noMore.value = false
  loadData()
}

async function quickAdd(product: any) {
  if (!userStore.requireLogin()) return
  try {
    await cartStore.addToCart(product.id)
    uni.showToast({ title: '已加入购物车', icon: 'success', duration: 800 })
  } catch {
    uni.showToast({ title: '加入失败', icon: 'none' })
  }
}

function goSearch() { uni.navigateTo({ url: '/pages/search/search' }) }
function goCategory(type: string) { 
  if (type === 'promotion') {
    uni.navigateTo({ url: '/pages/category/category?type=promotion' })
  } else {
    uni.switchTab({ url: '/pages/category/category' }) 
  }
}
function goProduct(id: number) { uni.navigateTo({ url: `/pages/product/detail?id=${id}` }) }
function goCoupons() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/coupon/list' })
}
function goOrders() {
  if (!userStore.requireLogin()) return
  uni.switchTab({ url: '/pages/order/list' }) 
}
function goAddress() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/address/list' })
}

function handleUserAction() {
  if (userStore.isLoggedIn) {
    uni.switchTab({ url: '/pages/user/user' })
  } else {
    uni.navigateTo({ url: '/pages/login/login' })
  }
}

onMounted(loadData)
onShow(loadData)
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  position: relative;
}

/* 1. Navbar Glass */
.nav-bar {
  position: fixed; top: 0; left: 0; right: 0;
  z-index: 200;
  border-bottom: 1px solid rgba(255,255,255,0.3);
  transition: all 0.4s var(--lg-bezier);
}
.nav-content {
  display: flex; align-items: center; padding: 10rpx 24rpx; height: 44px;
}
.nav-brand {
  display: none;
}
.nav-logo {
  height: 60rpx; width: 140rpx;
  margin-right: 20rpx;
}
.search-pill {
  flex: 1; height: 72rpx;
  display: flex; align-items: center; padding: 0 28rpx;
}
.search-icon { font-size: 28rpx; margin-right: 12rpx; opacity: 0.6; }
.search-text { font-size: 26rpx; color: #94a3b8; }

/* 2. Banner Area */
.banner-area { position: relative; height: 620rpx; z-index: 1; overflow: hidden; }
.main-swiper { height: 100%; width: 100%; }
.banner-img { width: 100%; height: 100%; }
.banner-gradient {
  position: absolute; bottom: 0; left: 0; right: 0; height: 240rpx;
  background: linear-gradient(to bottom, transparent, #f0f4f9);
  pointer-events: none;
}

/* 3. Greeting Bar (Floating Pill) - DELETED */
.service-island-section { padding: 40rpx 32rpx 0; margin-top: 0rpx; position: relative; z-index: 10; }
/* DELETED GREETING STYLES */
.greet-title { font-size: 36rpx; font-weight: 800; color: #1e293b; display: block; }
.greet-sub { font-size: 24rpx; color: #64748b; margin-top: 10rpx; display: block; }
.login-btn-pill {
  padding: 16rpx 36rpx; border-radius: 40rpx;
}

/* 4. Fluid Service Island */
.service-island {
  display: flex; height: 300rpx; gap: 24rpx; margin-bottom: 40rpx;
}
.island-item {
  position: relative; overflow: hidden;
  padding: 24rpx;
  flex: 1;
  border-radius: 48rpx !important;
  transition: all 0.3s var(--lg-bezier);
}
.hero-island {
  flex: 1.3;
  background: linear-gradient(135deg, rgba(59,130,246,0.15), rgba(59,130,246,0.05));
  border: 1px solid rgba(59,130,246,0.2);
  box-shadow: 0 12rpx 32rpx -8rpx rgba(59, 130, 246, 0.25);
}
.island-col-right {
  flex: 1; display: flex; flex-direction: column; gap: 24rpx;
}
.sub-island { flex: 1; display: flex; align-items: center; border-radius: 40rpx !important; }
.sub-island.tracking { 
  background: rgba(16,185,129,0.08); 
  border: 1px solid rgba(16,185,129,0.15);
  box-shadow: 0 8rpx 24rpx -6rpx rgba(16, 185, 129, 0.15);
}
.sub-island.promo { 
  background: rgba(245,158,11,0.08); 
  border: 1px solid rgba(245,158,11,0.15);
  box-shadow: 0 8rpx 24rpx -6rpx rgba(245, 158, 11, 0.15);
}

.island-title { font-size: 28rpx !important; font-weight: 900; color: #0f172a; display: block; }
.hero-island .island-title { font-size: 36rpx !important; }
.island-desc { font-size: 20rpx !important; color: #64748b; margin-top: 4rpx; display: block; }

.island-icon-3d {
  position: absolute; bottom: 8rpx; right: 16rpx; font-size: 80rpx;
  filter: drop-shadow(0 8rpx 8px rgba(0,0,0,0.1));
}
.island-icon-small {
  position: absolute; bottom: 10rpx; right: 10rpx; font-size: 38rpx;
  opacity: 0.8;
}

/* 5. Promo Section (Organic Blend) */
.promo-section { padding: 0 32rpx 48rpx; }
.promo-pill {
  display: flex; align-items: center; justify-content: space-between;
  padding: 32rpx 40rpx;
}
.promo-left { display: flex; align-items: baseline; color: #3b82f6; }
.p-big { font-size: 56rpx; font-weight: 900; font-family: 'DIN Alternate', sans-serif; }
.p-unit { font-size: 28rpx; font-weight: 700; margin: 0 6rpx; }
.promo-center { display: flex; flex-direction: column; margin-left: 24rpx; flex: 1; }
.p-act { font-size: 30rpx; font-weight: 800; color: #1e293b; }
.p-sub { font-size: 22rpx; color: #64748b; margin-top: 6rpx; }

/* 6. Product Gallery (Soft Glass) */
.gallery-section {
  background: rgba(255,255,255,0.2);
  backdrop-filter: blur(24px);
  border-radius: 56rpx 56rpx 0 0;
  padding: 40rpx 32rpx; min-height: 500rpx;
  border-top: 1px solid rgba(255,255,255,0.4);
}
.section-head {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 32rpx;
}
.sec-title { font-size: 36rpx; font-weight: 900; color: #0f172a; letter-spacing: 2rpx; }
.sec-tabs { display: flex; gap: 40rpx; }
.st-item { font-size: 28rpx; color: #94a3b8; font-weight: 600; transition: all 0.3s; }
.st-item.active { color: #3b82f6; position: relative; }
.st-item.active::after {
  content: ''; position: absolute; bottom: -8rpx; left: 50%; transform: translateX(-50%);
  width: 24rpx; height: 6rpx; background: #3b82f6; border-radius: 6rpx;
}

.product-gallery {
  display: flex; flex-wrap: wrap; gap: 24rpx;
}
.gallery-item {
  width: calc(50% - 12rpx);
  overflow: hidden;
}
.item-img-box { position: relative; height: 340rpx; background: rgba(248,250,252,0.3); }
.item-img-box.horizontal {
  height: 240rpx;
}
.item-img { width: 100%; height: 100%; display: block; }
.item-tag {
  position: absolute; top: 16rpx; left: 16rpx;
  z-index: 5;
}
.item-info { padding: 20rpx; }
.item-name {
  font-size: 28rpx; color: #334155; font-weight: 700;
  height: 40rpx; line-height: 1.4;
  margin-bottom: 8rpx;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.item-stats {
  margin-bottom: 12rpx;
}
.item-sales {
  font-size: 22rpx; color: #94a3b8; font-weight: 500;
}
.item-bottom {
  display: flex; justify-content: space-between; align-items: center;
}
.item-price { color: #ef4444; font-size: 26rpx; font-weight: 800; }
.price-num { font-size: 34rpx; }

.loading-more { text-align: center; padding: 40rpx; color: #94a3b8; font-size: 24rpx; font-weight: 500; }
.safe-area-blank { height: 120rpx; }

/* Sold Out Glass */
.item-soldout {
  position: absolute; inset: 0;
  background: rgba(255,255,255,0.6);
  backdrop-filter: blur(6px);
  display: flex; align-items: center; justify-content: center;
  z-index: 10;
}
.soldout-text {
  background: rgba(15, 23, 42, 0.7); color: #fff;
  padding: 10rpx 32rpx; border-radius: 40rpx;
  font-size: 24rpx; font-weight: 800;
}
</style>
