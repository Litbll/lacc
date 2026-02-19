<template>
  <view class="home-page">
    <!-- Custom Nav Bar with Glassmorphism Search -->
    <view class="nav-bar" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="nav-content">
        <text class="nav-brand">🚁 低空冷链</text>
        <view class="search-entry" @tap="goSearch">
          <text class="search-icon">🔍</text>
          <text class="search-placeholder">探索新鲜好物...</text>
        </view>
      </view>
    </view>

    <!-- Scroll Content -->
    <scroll-view
      scroll-y
      class="home-scroll"
      :style="{ paddingTop: (statusBarHeight + 50) + 'px' }"
      @scrolltolower="loadMore"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
      show-scrollbar="false"
    >
      <!-- Banner area with minimal styling -->
      <view class="banner-section" v-if="campaigns.length">
        <swiper class="banner-swiper" autoplay circular indicator-dots
          indicator-color="rgba(255,255,255,0.3)"
          indicator-active-color="#FFFFFF">
          <swiper-item v-for="c in campaigns" :key="c.id">
            <view class="banner-card">
              <view class="banner-glass">
                <text class="banner-title">{{ c.name }}</text>
                <text class="banner-desc">{{ c.description || '限时优惠 · 极速送达' }}</text>
              </view>
            </view>
          </swiper-item>
        </swiper>
      </view>

      <!-- Coupon Banner - Slender & Elegant -->
      <view class="coupon-banner" v-if="hasCoupons" @tap="goCoupons">
        <view class="coupon-left">
          <text class="coupon-tag">新人礼</text>
          <text class="coupon-msg">专享优惠券待领取</text>
        </view>
        <text class="coupon-btn">去领取 ›</text>
      </view>

      <!-- Feature Grid - Balanced & High-end -->
      <view class="feature-section">
        <view class="feat-row">
          <view class="feat-card sale" @tap="goCategory('')">
            <view class="feat-info">
              <text class="feat-title">限时特惠</text>
              <text class="feat-desc">低至5折起</text>
            </view>
            <text class="feat-emoji">🔥</text>
          </view>
          <view class="feat-card cold" @tap="goCategory('')">
            <view class="feat-info">
              <text class="feat-title">冷链直达</text>
              <text class="feat-desc">全线极速</text>
            </view>
            <text class="feat-emoji">❄️</text>
          </view>
        </view>
        <view class="feat-row">
          <view class="feat-card new" @tap="goCategory('')">
            <view class="feat-info">
              <text class="feat-title">新品尝鲜</text>
              <text class="feat-desc">当季上新</text>
            </view>
            <text class="feat-emoji">🌟</text>
          </view>
          <view class="feat-card quality" @tap="goCategory('')">
            <view class="feat-info">
              <text class="feat-title">品质保证</text>
              <text class="feat-desc">无忧退换</text>
            </view>
            <text class="feat-emoji">🛡️</text>
          </view>
        </view>
      </view>

      <!-- Main Section: For You -->
      <view class="main-section">
        <view class="section-header">
          <view class="title-with-bar">
            <view class="title-bar"></view>
            <text class="section-title">为您甄选</text>
          </view>
          <view class="sort-tabs">
            <view
              v-for="s in sortOptions"
              :key="s.value"
              class="sort-tab"
              :class="{ active: currentSort === s.value }"
              @tap="changeSort(s.value)"
            >
              <text>{{ s.label }}</text>
            </view>
          </view>
        </view>

        <!-- Product Grid - Dynamic Two Columns -->
        <view class="product-grid">
          <view class="product-card" v-for="p in allProducts" :key="p.id" @tap="goProduct(p.id)">
            <view class="product-img-wrap">
              <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="product-img" lazy-load />
              <view class="product-badge" v-if="p.cold_chain_type">
                {{ p.cold_chain_type === 'cold' ? '❄️ 冷藏' : '🧊 冷冻' }}
              </view>
              <view class="soldout-overlay" v-if="p.stock <= 0">
                <text class="soldout-text">补货中</text>
              </view>
            </view>
            
            <view class="product-content">
              <text class="product-name text-ellipsis-2">{{ p.name }}</text>
              
              <view class="product-meta">
                <view class="meta-tag" v-if="p.sales > 0">已售 {{ p.sales }}</view>
                <view class="meta-rating">
                  <text class="star-icon">⭐</text>
                  <text class="star-val">{{ p.rating?.toFixed(1) || '5.0' }}</text>
                </view>
              </view>

              <view class="product-price-row">
                <view class="price-box">
                  <text class="symbol">¥</text>
                  <text class="integer">{{ Math.floor(p.price) }}</text>
                  <text class="decimal">.{{ (p.price % 1).toFixed(2).split('.')[1] || '00' }}</text>
                </view>
                <view class="add-btn" v-if="p.stock > 0" @tap.stop="quickAdd(p)">
                  <text class="plus">+</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <!-- Loading / Footer States -->
        <view class="footer-states" v-if="allProducts.length">
          <text class="footer-text">{{ noMore ? '— 已展示全部精选商品 —' : '正在探索更多...' }}</text>
        </view>

        <!-- Empty State -->
        <view class="empty-state" v-if="!loading && !allProducts.length">
          <text class="empty-icon">📦</text>
          <text class="empty-msg">当前暂无精选好物</text>
          <view class="refresh-btn" @tap="onRefresh">点击刷新</view>
        </view>
      </view>

      <view class="safe-area-bottom"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()
const statusBarHeight = ref(44)

// Data
const campaigns = ref<any[]>([])
const categories = ref<any[]>([])
const allProducts = ref<any[]>([])
const hasCoupons = ref(false)
const loading = ref(false)
const refreshing = ref(false)
const noMore = ref(false)
const currentSort = ref('')
const offset = ref(0)
const limit = 10

const sortOptions = [
  { label: '精选', value: '' },
  { label: '热销', value: 'sales' },
  { label: '价格', value: 'price' },
  { label: '好评', value: 'rating' },
]

uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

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

    // Mock campaigns for visual fill
    campaigns.value = [
      { id: 1, name: '春季鲜果节', description: '产地直供，极速送达' },
      { id: 2, name: '冷链极速达', description: '无人机配送，锁定新鲜' }
    ]

    if (userStore.isLoggedIn) {
      try {
        const cRes: any = await request({ url: '/coupons/available', showError: false })
        hasCoupons.value = ((cRes as any)?.data || []).length > 0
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

function changeSort(sort: string) {
  if (currentSort.value === sort) return
  currentSort.value = sort
  offset.value = 0
  noMore.value = false
  allProducts.value = []
  loadData()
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
function goCategory(code: string) { uni.switchTab({ url: '/pages/category/category' }) }
function goProduct(id: number) { uni.navigateTo({ url: `/pages/product/detail?id=${id}` }) }
function goCoupons() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/coupon/list' })
}

onMounted(loadData)
onShow(loadData)
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: #fcfdfe;
}

/* Nav Bar: Premium Dark Gradient */
.nav-bar {
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 200;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
}
.nav-content {
  display: flex;
  align-items: center;
  padding: 10rpx 24rpx;
  height: 44px;
}
.nav-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: #FFFFFF;
  margin-right: 24rpx;
  letter-spacing: 1rpx;
}
.search-entry {
  flex: 1;
  display: flex;
  align-items: center;
  height: 68rpx;
  padding: 0 32rpx;
  background: rgba(255,255,255,0.1);
  border-radius: 34rpx;
  backdrop-filter: blur(10px);
}
.search-icon { font-size: 26rpx; margin-right: 12rpx; opacity: 0.6; }
.search-placeholder { font-size: 26rpx; color: rgba(255,255,255,0.4); }

/* Banner Section */
.banner-section {
  padding: 24rpx;
}
.banner-swiper {
  height: 280rpx;
  border-radius: 28rpx;
  overflow: hidden;
  box-shadow: 0 12rpx 30rpx rgba(0,0,0,0.06);
}
.banner-card {
  width: 100%; height: 100%;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  display: flex;
  align-items: flex-end;
  padding: 32rpx;
}
.banner-glass {
  background: rgba(255,255,255,0.15);
  backdrop-filter: blur(8px);
  padding: 20rpx 30rpx;
  border-radius: 20rpx;
  border: 1px solid rgba(255,255,255,0.1);
}
.banner-title { font-size: 36rpx; font-weight: 800; color: #fff; display: block; }
.banner-desc { font-size: 22rpx; color: rgba(255,255,255,0.8); margin-top: 4rpx; display: block; }

/* Coupon Banner */
.coupon-banner {
  margin: 0 24rpx 24rpx;
  padding: 16rpx 24rpx;
  background: #fff;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 4rpx 20rpx rgba(0,0,0,0.02);
  border: 1px solid #f1f5f9;
}
.coupon-left { display: flex; align-items: center; gap: 16rpx; }
.coupon-tag { 
  background: #fee2e2; color: #ef4444; font-size: 20rpx; font-weight: 700;
  padding: 4rpx 12rpx; border-radius: 6rpx;
}
.coupon-msg { font-size: 24rpx; color: #475569; font-weight: 600; }
.coupon-btn { font-size: 22rpx; color: #ef4444; font-weight: 700; }

/* Feature Section */
.feature-section {
  padding: 0 24rpx;
}
.feat-row {
  display: flex;
  gap: 20rpx;
  margin-bottom: 20rpx;
}
.feat-card {
  flex: 1;
  padding: 28rpx 24rpx;
  border-radius: 24rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 8rpx 24rpx rgba(0,0,0,0.02);
}
.feat-card.sale { background: linear-gradient(135deg, #fff7ed, #ffedd5); }
.feat-card.cold { background: linear-gradient(135deg, #f0f9ff, #e0f2fe); }
.feat-card.new { background: linear-gradient(135deg, #fefce8, #fef9c3); }
.feat-card.quality { background: linear-gradient(135deg, #f0fdf4, #dcfce7); }

.feat-info { display: flex; flex-direction: column; }
.feat-title { font-size: 28rpx; font-weight: 800; color: #1e293b; }
.feat-desc { font-size: 20rpx; color: #94a3b8; margin-top: 4rpx; font-weight: 500; }
.feat-emoji { font-size: 40rpx; }

/* Main Section */
.main-section {
  padding: 10rpx 24rpx;
}
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24rpx;
}
.title-with-bar { display: flex; align-items: center; }
.title-bar { width: 8rpx; height: 32rpx; background: #3b82f6; border-radius: 4rpx; margin-right: 16rpx; }
.section-title { font-size: 34rpx; font-weight: 800; color: #1e293b; }

.sort-tabs { display: flex; background: #f1f5f9; padding: 6rpx; border-radius: 30rpx; }
.sort-tab { 
  padding: 10rpx 24rpx; border-radius: 24rpx; transition: all 0.2s;
  font-size: 22rpx; color: #64748b; font-weight: 600;
}
.sort-tab.active { background: #fff; color: #1e293b; box-shadow: 0 4rpx 10rpx rgba(0,0,0,0.05); }

/* Product Grid */
.product-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 20rpx;
}
.product-card {
  width: calc(50% - 10rpx);
  background: #fff;
  border-radius: 28rpx;
  overflow: hidden;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.03);
  border: 1px solid #f8fafc;
}
.product-img-wrap {
  position: relative;
  width: 100%;
  height: 340rpx;
}
.product-img { width: 100%; height: 100%; }
.product-badge {
  position: absolute;
  top: 16rpx; left: 16rpx;
  background: rgba(255,255,255,0.9);
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  font-size: 18rpx;
  font-weight: 700;
  color: #3b82f6;
}
.soldout-overlay {
  position: absolute; inset: 0;
  background: rgba(255,255,255,0.6);
  display: flex; align-items: center; justify-content: center;
  backdrop-filter: blur(2px);
}
.soldout-text {
  background: rgba(0,0,0,0.4);
  color: #fff; padding: 6rpx 20rpx; border-radius: 20rpx;
  font-size: 20rpx; font-weight: 700;
}

.product-content { padding: 20rpx; }
.product-name { font-size: 28rpx; font-weight: 600; color: #334155; line-height: 1.4; height: 78rpx; }

.product-meta {
  display: flex; align-items: center; gap: 16rpx; margin-top: 12rpx;
}
.meta-tag { background: #f1f5f9; color: #94a3b8; font-size: 18rpx; padding: 2rpx 10rpx; border-radius: 6rpx; }
.meta-rating { display: flex; align-items: center; gap: 4rpx; }
.star-icon { font-size: 18rpx; }
.star-val { font-size: 20rpx; color: #f59e0b; font-weight: 700; }

.product-price-row {
  display: flex; justify-content: space-between; align-items: flex-end;
  margin-top: 16rpx;
}
.price-box { color: #f43f5e; }
.price-box .symbol { font-size: 24rpx; font-weight: 700; }
.price-box .integer { font-size: 40rpx; font-weight: 800; }
.price-box .decimal { font-size: 24rpx; font-weight: 700; }

.add-btn {
  width: 54rpx; height: 54rpx;
  background: linear-gradient(135deg, #1e293b, #334155);
  border-radius: 18rpx;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 4rpx 12rpx rgba(15,23,42,0.15);
}
.add-btn .plus { color: #fff; font-size: 32rpx; font-weight: 700; }

/* States */
.footer-states { padding: 60rpx 0; text-align: center; }
.footer-text { font-size: 22rpx; color: #cbd5e1; letter-spacing: 2rpx; }

.empty-state {
  display: flex; flex-direction: column; align-items: center; padding-top: 120rpx;
}
.empty-icon { font-size: 120rpx; opacity: 0.2; }
.empty-msg { font-size: 26rpx; color: #94a3b8; margin: 24rpx 0 32rpx; }
.refresh-btn { 
  font-size: 24rpx; color: #3b82f6; border: 1px solid #3b82f6;
  padding: 10rpx 40rpx; border-radius: 40rpx;
}

.safe-area-bottom { height: env(safe-area-inset-bottom); }
.text-ellipsis-2 {
  display: -webkit-box; -webkit-box-orient: vertical;
  -webkit-line-clamp: 2; overflow: hidden;
}
</style>
