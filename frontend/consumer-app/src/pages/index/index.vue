<template>
  <view class="home-page">
    <!-- Custom Nav Bar -->
    <view class="nav-bar" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="nav-content">
        <text class="nav-brand">🚁 低空冷链</text>
        <view class="search-entry" @tap="goSearch">
          <text class="search-icon">🔍</text>
          <text class="search-placeholder">搜索商品...</text>
        </view>
      </view>
    </view>

    <!-- Scroll Content -->
    <scroll-view
      scroll-y
      class="home-scroll"
      :style="{ paddingTop: (statusBarHeight + 44) + 'px' }"
      @scrolltolower="loadMore"
      refresher-enabled
      :refresher-triggered="refreshing"
      @refresherrefresh="onRefresh"
    >
      <!-- Banner Swiper -->
      <view class="banner-wrap" v-if="campaigns.length">
        <swiper class="banner-swiper" autoplay circular indicator-dots
          indicator-color="rgba(255,255,255,0.3)"
          indicator-active-color="#FFFFFF">
          <swiper-item v-for="c in campaigns" :key="c.id">
            <view class="banner-card">
              <view class="banner-text-area">
                <text class="banner-title">{{ c.name }}</text>
                <text class="banner-desc">{{ c.description || '限时优惠' }}</text>
              </view>
            </view>
          </swiper-item>
        </swiper>
      </view>

      <!-- Category Row -->
      <view class="category-card" v-if="categories.length">
        <scroll-view scroll-x :show-scrollbar="false" class="category-scroll">
          <view class="category-row">
            <view class="category-item" v-for="cat in categories" :key="cat.code" @tap="goCategory(cat.code)">
              <view class="cat-icon-box">
                <text class="cat-icon">{{ getCategoryIcon(cat.code) }}</text>
              </view>
              <text class="cat-label">{{ cat.name }}</text>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- Coupon Banner -->
      <view class="coupon-strip" v-if="hasCoupons" @tap="goCoupons">
        <text class="coupon-emoji">🏷️</text>
        <text class="coupon-msg">新人专属优惠券，点击领取</text>
        <text class="coupon-go">领取 ›</text>
      </view>

      <!-- Service Highlights -->
      <view class="feature-grid">
        <view class="feature-item feat-sale" @tap="goCategory('')">
          <view class="feat-icon-box"><text class="feat-icon">🔥</text></view>
          <view class="feat-text">
            <text class="feat-title">限时特惠</text>
            <text class="feat-sub">低至5折起</text>
          </view>
        </view>
        <view class="feature-item feat-cold" @tap="goCategory('')">
          <view class="feat-icon-box"><text class="feat-icon">❄️</text></view>
          <view class="feat-text">
            <text class="feat-title">冷链直达</text>
            <text class="feat-sub">全程温控</text>
          </view>
        </view>
        <view class="feature-item feat-new" @tap="goCategory('')">
          <view class="feat-icon-box"><text class="feat-icon">🌟</text></view>
          <view class="feat-text">
            <text class="feat-title">新品尝鲜</text>
            <text class="feat-sub">当季好物</text>
          </view>
        </view>
        <view class="feature-item feat-quality" @tap="goCategory('')">
          <view class="feat-icon-box"><text class="feat-icon">🛡️</text></view>
          <view class="feat-text">
            <text class="feat-title">品质保证</text>
            <text class="feat-sub">无忧售后</text>
          </view>
        </view>
      </view>

      <!-- All Products -->
      <view class="section-block">
        <view class="sec-header">
          <view class="sec-title-row">
            <view class="sec-dot all"></view>
            <text class="sec-title">为你精选</text>
          </view>
        </view>

        <!-- Sort Tabs -->
        <view class="sort-bar">
          <view
            v-for="s in sortOptions"
            :key="s.value"
            class="sort-chip"
            :class="{ active: currentSort === s.value }"
            @tap="changeSort(s.value)"
          >
            <text>{{ s.label }}</text>
          </view>
        </view>

        <!-- Product Grid -->
        <view class="prod-grid">
          <view class="prod-card" v-for="p in allProducts" :key="p.id" @tap="goProduct(p.id)">
            <view class="prod-img-box">
              <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="prod-img" />
              <!-- Cold chain badge -->
              <view class="chain-badge cold" v-if="p.cold_chain_type === 'cold'">
                <text>❄️ 冷藏</text>
              </view>
              <view class="chain-badge frozen" v-else-if="p.cold_chain_type === 'frozen'">
                <text>🧊 冷冻</text>
              </view>
              <!-- Sold out -->
              <view class="sold-out-mask" v-if="p.stock <= 0">
                <text class="sold-out-label">售罄</text>
              </view>
            </view>
            <view class="prod-detail">
              <text class="prod-name">{{ p.name }}</text>
              <view class="prod-footer">
                <view class="prod-price-area">
                  <text class="prod-yen">¥</text>
                  <text class="prod-price">{{ p.price.toFixed(2) }}</text>
                </view>
                <view class="prod-add" v-if="p.stock > 0" @tap.stop="quickAdd(p)">
                  <text>+</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <!-- Loading / No More -->
        <view class="load-tip" v-if="allProducts.length">
          <view class="load-line"></view>
          <text class="load-text">{{ noMore ? '已经到底啦' : '加载中...' }}</text>
          <view class="load-line"></view>
        </view>

        <!-- Empty -->
        <view class="empty-box" v-if="!loading && !allProducts.length">
          <text class="empty-emoji">📦</text>
          <text class="empty-msg">暂无商品</text>
          <text class="empty-sub">下拉刷新试试</text>
        </view>
      </view>

      <!-- Bottom spacer for tab bar -->
      <view style="height: 140rpx;"></view>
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
  { label: '综合', value: '' },
  { label: '销量', value: 'sales' },
  { label: '价格', value: 'price' },
  { label: '评分', value: 'rating' },
]

const categoryIcons: Record<string, string> = {
  fruit: '🍎', vegetable: '🥬', meat: '🥩', seafood: '🦐',
  dairy: '🥛', frozen: '🧊', drink: '🥤', snack: '🍪',
}

uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

function getCategoryIcon(code: string): string {
  return categoryIcons[code] || '📦'
}

function formatSales(n: number): string {
  if (!n) return '0'
  if (n >= 10000) return (n / 10000).toFixed(1) + '万'
  if (n >= 1000) return (n / 1000).toFixed(1) + 'k'
  return String(n)
}

async function loadData() {
  loading.value = true
  try {
    const [catRes, prodRes] = await Promise.all([
      request({ url: '/products/categories', showError: false }),
      request({ url: `/products/list?limit=${limit}&offset=0${currentSort.value ? '&sort=' + currentSort.value : ''}`, showError: false }),
    ])
    categories.value = (catRes as any)?.data || []
    allProducts.value = (prodRes as any)?.data || []
    offset.value = allProducts.value.length
    noMore.value = allProducts.value.length < limit

    try {
      // Endpoint not ready yet
      // const campRes: any = await request({ url: '/marketing/campaigns/public', showError: false })
      // campaigns.value = (campRes as any)?.data || []
      campaigns.value = []
    } catch { campaigns.value = [] }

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
    //
  } finally {
    loading.value = false
  }
}

function changeSort(sort: string) {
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
  await cartStore.addToCart(product.id)
}

function goSearch() {
  uni.navigateTo({ url: '/pages/search/search' })
}
function goCategory(code: string) {
  uni.switchTab({ url: '/pages/category/category' })
}
function goProduct(id: number) {
  uni.navigateTo({ url: `/pages/product/detail?id=${id}` })
}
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
  background: #F5F6FA;
}

/* ========== Nav Bar ========== */
.nav-bar {
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 200;
  background: linear-gradient(135deg, #1A2A3A 0%, #2C3E50 100%);
}
.nav-content {
  display: flex;
  align-items: center;
  padding: 8rpx 24rpx;
  height: 44px;
}
.nav-brand {
  font-size: 32rpx;
  font-weight: 800;
  color: #FFFFFF;
  margin-right: 20rpx;
  white-space: nowrap;
  letter-spacing: 2rpx;
}
.search-entry {
  flex: 1;
  display: flex;
  align-items: center;
  height: 64rpx;
  padding: 0 28rpx;
  background: rgba(255,255,255,0.12);
  border-radius: 32rpx;
  border: 1rpx solid rgba(255,255,255,0.08);
}
.search-icon {
  font-size: 26rpx;
  margin-right: 12rpx;
}
.search-placeholder {
  font-size: 26rpx;
  color: rgba(255,255,255,0.5);
}

/* ========== Banner ========== */
.banner-wrap {
  padding: 20rpx 24rpx 0;
}
.banner-swiper {
  height: 260rpx;
  border-radius: 24rpx;
  overflow: hidden;
}
.banner-card {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #667EEA 0%, #764BA2 100%);
  display: flex;
  align-items: flex-end;
}
.banner-text-area {
  padding: 28rpx 32rpx;
  width: 100%;
  background: linear-gradient(transparent, rgba(0,0,0,0.35));
}
.banner-title {
  font-size: 34rpx;
  font-weight: 700;
  color: #FFF;
  display: block;
}
.banner-desc {
  font-size: 24rpx;
  color: rgba(255,255,255,0.75);
  margin-top: 6rpx;
  display: block;
}

/* ========== Categories ========== */
.category-card {
  margin: 20rpx 24rpx 0;
  background: #FFFFFF;
  border-radius: 24rpx;
  padding: 24rpx 0;
  box-shadow: 0 2rpx 16rpx rgba(0,0,0,0.04);
}
.category-row {
  display: flex;
  padding: 0 20rpx;
  white-space: nowrap;
}
.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 0 16rpx;
  flex-shrink: 0;
  min-width: 100rpx;
}
.cat-icon-box {
  width: 88rpx;
  height: 88rpx;
  border-radius: 22rpx;
  background: linear-gradient(145deg, #F8F9FC, #EEF0F5);
  display: flex;
  align-items: center;
  justify-content: center;
}
.cat-icon {
  font-size: 38rpx;
}
.cat-label {
  font-size: 22rpx;
  color: #555;
  margin-top: 10rpx;
  font-weight: 500;
}

/* ========== Coupon Strip ========== */
.coupon-strip {
  margin: 20rpx 24rpx 0;
  padding: 18rpx 24rpx;
  background: linear-gradient(135deg, #FFF8EE 0%, #FFF2DD 100%);
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  border: 1rpx solid rgba(230,130,0,0.1);
}
.coupon-emoji {
  font-size: 30rpx;
  margin-right: 12rpx;
}
.coupon-msg {
  flex: 1;
  font-size: 24rpx;
  color: #C67600;
  font-weight: 500;
}
.coupon-go {
  font-size: 22rpx;
  color: #E68A00;
  font-weight: 600;
  padding: 6rpx 16rpx;
  background: rgba(230,138,0,0.12);
  border-radius: 20rpx;
}

/* ========== Section Block ========== */
.section-block {
  margin-top: 20rpx;
}
.sec-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28rpx 16rpx;
}
.sec-title-row {
  display: flex;
  align-items: center;
}
.sec-dot {
  width: 8rpx;
  height: 28rpx;
  border-radius: 4rpx;
  margin-right: 12rpx;
}
.sec-dot.hot {
  background: linear-gradient(180deg, #FF6B2B, #FF3D00);
}
.sec-dot.all {
  background: linear-gradient(180deg, #4A90D9, #2C6CB5);
}
.sec-title {
  font-size: 32rpx;
  font-weight: 700;
  color: #222;
}
.sec-more {
  font-size: 24rpx;
  color: #999;
}

/* ========== Feature Highlights Grid ========== */
.feature-grid {
  display: flex;
  flex-wrap: wrap;
  padding: 20rpx 16rpx 0;
}
.feature-item {
  width: calc(50% - 16rpx);
  margin: 0 8rpx 16rpx;
  display: flex;
  align-items: center;
  padding: 24rpx 20rpx;
  border-radius: 20rpx;
  box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.04);
}
.feat-sale {
  background: linear-gradient(135deg, #FFF4EC, #FFE8D6);
}
.feat-cold {
  background: linear-gradient(135deg, #EBF5FF, #D6ECFF);
}
.feat-new {
  background: linear-gradient(135deg, #FFF9E6, #FFF0BF);
}
.feat-quality {
  background: linear-gradient(135deg, #EDFCF0, #D1F5D9);
}
.feat-icon-box {
  width: 72rpx;
  height: 72rpx;
  border-radius: 18rpx;
  background: rgba(255,255,255,0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16rpx;
  flex-shrink: 0;
}
.feat-icon {
  font-size: 34rpx;
}
.feat-text {
  display: flex;
  flex-direction: column;
}
.feat-title {
  font-size: 26rpx;
  font-weight: 700;
  color: #333;
}
.feat-sub {
  font-size: 20rpx;
  color: #999;
  margin-top: 4rpx;
}

/* ========== Sold Out ========== */
.sold-out-mask {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(255,255,255,0.75);
  display: flex;
  align-items: center;
  justify-content: center;
}
.sold-out-label {
  font-size: 24rpx;
  font-weight: 600;
  color: #FFF;
  background: rgba(0,0,0,0.45);
  padding: 8rpx 28rpx;
  border-radius: 20rpx;
  letter-spacing: 4rpx;
}

/* ========== Sort Bar ========== */
.sort-bar {
  display: flex;
  padding: 0 24rpx 20rpx;
}
.sort-chip {
  padding: 10rpx 28rpx;
  margin-right: 16rpx;
  font-size: 24rpx;
  color: #888;
  border-radius: 28rpx;
  background: #FFFFFF;
  box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.04);
  transition: all 0.2s;
}
.sort-chip.active {
  color: #FFF;
  background: linear-gradient(135deg, #2C3E50, #3D5166);
  font-weight: 600;
  box-shadow: 0 4rpx 12rpx rgba(44,62,80,0.25);
}

/* ========== Product Grid ========== */
.prod-grid {
  display: flex;
  flex-wrap: wrap;
  padding: 0 16rpx;
}
.prod-card {
  width: calc(50% - 20rpx);
  margin: 0 10rpx 20rpx;
  background: #FFFFFF;
  border-radius: 20rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 20rpx rgba(0,0,0,0.05);
}
.prod-img-box {
  position: relative;
  width: 100%;
  height: 320rpx;
  background: #F0F1F5;
}
.prod-img {
  width: 100%;
  height: 100%;
}

/* Cold chain badge */
.chain-badge {
  position: absolute;
  top: 14rpx;
  left: 14rpx;
  padding: 4rpx 14rpx;
  border-radius: 10rpx;
  font-size: 20rpx;
  font-weight: 500;
  backdrop-filter: blur(8px);
}
.chain-badge.cold {
  background: rgba(24, 144, 255, 0.85);
  color: #FFF;
}
.chain-badge.frozen {
  background: rgba(19, 194, 194, 0.85);
  color: #FFF;
}

.prod-detail {
  padding: 14rpx 18rpx 18rpx;
}
.prod-name {
  font-size: 26rpx;
  font-weight: 500;
  color: #333;
  line-height: 1.45;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
  min-height: 72rpx;
}
.prod-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 12rpx;
}
.prod-price-area {
  display: flex;
  align-items: baseline;
}
.prod-yen {
  font-size: 22rpx;
  font-weight: 700;
  color: #E64A19;
  margin-right: 2rpx;
}
.prod-price {
  font-size: 34rpx;
  font-weight: 800;
  color: #E64A19;
}
.prod-add {
  width: 48rpx;
  height: 48rpx;
  background: linear-gradient(135deg, #2C3E50, #3D5166);
  color: #FFF;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32rpx;
  font-weight: 700;
  box-shadow: 0 4rpx 12rpx rgba(44,62,80,0.3);
}

/* ========== Load Tip ========== */
.load-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24rpx 60rpx;
}
.load-line {
  flex: 1;
  height: 1rpx;
  background: #E0E0E0;
}
.load-text {
  font-size: 22rpx;
  color: #CCC;
  padding: 0 20rpx;
}

/* ========== Empty State ========== */
.empty-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 100rpx 0 60rpx;
}
.empty-emoji {
  font-size: 80rpx;
  margin-bottom: 20rpx;
  opacity: 0.3;
}
.empty-msg {
  font-size: 28rpx;
  color: #999;
  font-weight: 500;
}
.empty-sub {
  font-size: 22rpx;
  color: #CCC;
  margin-top: 8rpx;
}
</style>
