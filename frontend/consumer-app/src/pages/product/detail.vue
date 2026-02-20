<template>
  <view class="detail-page" v-if="product">
    <!-- Custom Top Nav (Floating) -->
    <view class="floating-nav" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="nav-back" @tap="goBack">
        <text class="icon-back">‹</text>
      </view>
    </view>

    <!-- Hero Image Area -->
    <view class="hero-section">
      <view class="lg-parallax-wrap">
        <image 
          :src="product.image_url || '/static/placeholder.png'" 
          mode="aspectFill" 
          class="hero-image lg-parallax-img" 
          :style="{ transform: `translateY(${parallaxOffset}px) scale(${1 + Math.abs(parallaxOffset)/1000})` }"
        />
        <view class="lg-glass-refraction"></view>
      </view>
      <view class="hero-overlay"></view>
      <view class="water-glass-overlay"></view>
      
      <view class="soldout-badge" v-if="product.stock <= 0">
        <text>补货进行中</text>
      </view>
    </view>

    <!-- Main Content Flow -->
    <view class="content-flow">
      <!-- Info Card: Glassmorphism -->
      <view class="glass-card main-info">
        <view class="price-row">
          <view class="price-box">
            <text class="symbol">¥</text>
            <text class="integer">{{ Math.floor(product.price) }}</text>
            <text class="decimal">.{{ (product.price % 1).toFixed(2).split('.')[1] || '00' }}</text>
          </view>
          <view class="stats-box">
            <view class="stat-tag rating">
              <text>⭐</text>
              <text>{{ product.rating.toFixed(1) }}</text>
            </view>
            <view class="stat-tag sales">
              <text>销量 {{ product.sales }}</text>
            </view>
          </view>
        </view>

        <text class="product-title">{{ product.name }}</text>
        
        <view class="delivery-highlight">
          <view class="dh-item">
            <text class="dh-icon">🚁</text>
            <text class="dh-text">无人机极速达</text>
          </view>
          <view class="dh-divider"></view>
          <view class="dh-item">
            <text class="dh-icon">❄️</text>
            <text class="dh-text">全程冷链控温</text>
          </view>
        </view>
      </view>

      <!-- Delivery Path: Service UI -->
      <view class="glass-card journey-section">
        <view class="section-title">
          <text class="title-bar"></text>
          <text>配送流程同步</text>
        </view>
        <view class="journey-flow">
          <view class="node" :class="{ active: activeStep >= 0 }">
            <view class="node-dot-h"></view>
            <text class="node-label">仓库分拣</text>
          </view>
          <view class="node-line-h" :class="{ 'line-active': activeStep >= 1 }"></view>
          <view class="node" :class="{ active: activeStep >= 1 }">
            <view class="drone-box">
              <text class="drone-icon">🚁</text>
              <view class="drone-trail" v-if="activeStep === 1"></view>
            </view>
            <text class="node-label">空域飞行</text>
          </view>
          <view class="node-line-h dash" :class="{ 'line-active': activeStep >= 2 }"></view>
          <view class="node" :class="{ active: activeStep >= 2 }">
            <view class="node-dot-h finish"></view>
            <text class="node-label">极速交付</text>
          </view>
        </view>
      </view>

      <!-- Specs Card -->
      <view class="glass-card specs-section">
        <view class="section-title">
          <text class="title-bar"></text>
          <text>商品规格</text>
        </view>
        <view class="specs-grid">
          <view class="spec-item">
            <text class="spec-label">库存状态</text>
            <text class="spec-val">{{ product.stock > 0 ? product.stock + ' 件' : '售罄' }}</text>
          </view>
          <view class="spec-item">
            <text class="spec-label">冷链分级</text>
            <text class="spec-val">{{ product.cold_chain_type === 'cold' ? '标准冷藏' : '深冻存储' }}</text>
          </view>
          <view class="spec-item">
            <text class="spec-label">配送环境</text>
            <text class="spec-val">恒温 2-8℃</text>
          </view>
          <view class="spec-item">
            <text class="spec-label">预计时长</text>
            <text class="spec-val">约30分钟</text>
          </view>
        </view>
      </view>

      <!-- Description Card -->
      <view class="glass-card desc-section">
        <view class="section-title">
          <text class="title-bar"></text>
          <text>详细描述</text>
        </view>
        <view class="rich-text-area">
          <text class="desc-content">{{ product.description || '精选货源，产地直供，确保每一份极致新鲜。' }}</text>
        </view>
      </view>

      <!-- Reviews Section -->
      <view class="glass-card reviews-section" v-if="reviews.length">
        <view class="section-header">
          <view class="section-title">
            <text class="title-bar"></text>
            <text>用户真评</text>
          </view>
          <text class="more-link">全部 ({{ reviews.length }}) ›</text>
        </view>
        
        <view class="review-list">
          <view v-for="(r, idx) in reviews" :key="r.id" class="review-item">
            <view class="user-info">
              <view class="user-avatar" :style="{ background: avatarColors[idx % 4] }">
                <text>{{ r.user_name?.[0] || 'U' }}</text>
              </view>
              <view class="user-meta">
                <text class="user-name">{{ r.user_name || '匿名用户' }}</text>
                <view class="star-row">
                  <text v-for="n in 5" :key="n" :class="{ yellow: n <= r.rating }">★</text>
                </view>
              </view>
              <text class="review-date">{{ formatDate(r.created_at) }}</text>
            </view>
            <text class="review-text">{{ r.comment }}</text>
          </view>
        </view>
      </view>

      <view class="bottom-spacer"></view>
    </view>

    <!-- Floating Action Bar -->
    <view class="action-bar-wrap">
      <view class="action-bar glass-pill">
        <view class="cart-entry" @tap="goCart">
          <view class="cart-icon-box">
            <text class="icon">🛒</text>
            <text class="count" v-if="cartCount > 0">{{ cartCount }}</text>
          </view>
          <text class="label">购物车</text>
        </view>
        
        <view class="btn-group">
          <view class="btn-item add-cart" @tap="addToCart" v-if="product.stock > 0">
            <text>加入购物车</text>
          </view>
          <view class="btn-item buy-now" @tap="buyNow" v-if="product.stock > 0">
            <text>立即购买</text>
          </view>
          <view class="btn-item disabled" v-else>
            <text>补货补货中...</text>
          </view>
        </view>
      </view>
    </view>
  </view>

  <!-- Loading Placeholder -->
  <view class="loading-state" v-else>
    <view class="skeleton-hero"></view>
    <view class="skeleton-card"></view>
    <view class="skeleton-card"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()
const product = ref<any>(null)
const reviews = ref<any[]>([])
const productId = ref(0)
const statusBarHeight = ref(44)
const parallaxOffset = ref(0)
const activeStep = ref(0)
const avatarColors = ['#E0F2FE', '#FFEDD5', '#DCFCE7', '#FEE2E2']

const cartCount = computed(() => cartStore.totalCount)

onLoad((query: any) => {
  productId.value = Number(query?.id || 0)
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
  loadProduct()
})

import { onPageScroll } from '@dcloudio/uni-app'
onPageScroll((e: any) => {
  // Parallax factor: 0.3 means image moves at 30% speed of scroll
  parallaxOffset.value = e.scrollTop * 0.3
})

onMounted(() => {
  // Cycle the active delivery step for visual flair
  setInterval(() => {
    activeStep.value = (activeStep.value + 1) % 3
  }, 3000)
})

async function loadProduct() {
  try {
    const res: any = await request({ url: `/products/${productId.value}` })
    product.value = res?.data
    // Mock reviews if empty to showcase design
    try {
      const rRes: any = await request({ url: `/feedback/public?product_id=${productId.value}&limit=3`, showError: false })
      reviews.value = rRes?.data || []
    } catch { 
      reviews.value = [] 
    }
  } catch {
    uni.showToast({ title: '商品不存在', icon: 'none' })
  }
}

async function addToCart() {
  if (!product.value || product.value.stock <= 0) return
  if (!userStore.requireLogin()) return
  try {
    await cartStore.addToCart(product.value.id)
    uni.showToast({ title: '已加入购物车', icon: 'success' })
  } catch (err) {
    uni.showToast({ title: '操作失败', icon: 'none' })
  }
}

function buyNow() {
  if (!product.value || product.value.stock <= 0) return
  if (!userStore.requireLogin()) return
  cartStore.addToCart(product.value.id).then(() => {
    uni.switchTab({ url: '/pages/cart/cart' })
  })
}

function goCart() { uni.switchTab({ url: '/pages/cart/cart' }) }
function goBack() { uni.navigateBack() }
function formatDate(d: string) { return d ? d.substring(0, 10) : '' }
</script>

<style scoped>
.detail-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
  position: relative;
}

/* Floating Nav */
.floating-nav {
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 500;
  padding-left: 30rpx;
}
.nav-back {
  width: 70rpx; height: 70rpx;
  background: rgba(255,255,255,0.15);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.25);
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
}
.nav-back:active {
  background: rgba(255,255,255,0.3);
  box-shadow: 0 0 24rpx rgba(255,255,255,0.3);
}
.icon-back { color: #fff; font-size: 50rpx; margin-top: -6rpx; }

/* Hero Section */
.hero-section {
  position: relative;
  width: 100%;
  height: 700rpx;
}
.hero-image { width: 100%; height: 100%; }
.hero-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(to bottom, rgba(0,0,0,0.2) 0%, transparent 40%, #e8edf5 100%);
}
.water-glass-overlay {
  position: absolute; inset: 0;
  background: radial-gradient(circle at 20% 30%, rgba(255,255,255,0.15) 0%, transparent 60%);
  animation: shimmer-hero 8s infinite alternate ease-in-out;
}
@keyframes shimmer-hero {
  0% { opacity: 0.3; transform: scale(1); }
  100% { opacity: 0.6; transform: scale(1.2); }
}

.soldout-badge {
  position: absolute; top: 200rpx; left: 50%;
  transform: translateX(-50%);
  background: rgba(0,0,0,0.4);
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  color: #fff; padding: 12rpx 40rpx;
  border-radius: 40rpx; font-size: 24rpx; font-weight: 700;
  border: 1px solid rgba(255,255,255,0.1);
}

/* Content Flow */
.content-flow {
  position: relative;
  margin-top: -100rpx;
  padding: 0 24rpx 180rpx;
}

.glass-card {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-radius: 32rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  position: relative; overflow: hidden;
}
.glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}

/* Info Card */
.main-info .price-row {
  display: flex; justify-content: space-between; align-items: flex-end;
}
.price-box { color: #f43f5e; }
.price-box .symbol { font-size: 32rpx; font-weight: 700; }
.price-box .integer { font-size: 60rpx; font-weight: 800; }
.price-box .decimal { font-size: 36rpx; font-weight: 700; }

.stats-box { display: flex; gap: 16rpx; }
.stat-tag {
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  padding: 8rpx 16rpx; border-radius: 12rpx;
  font-size: 22rpx; font-weight: 600; color: #64748b;
  box-shadow: inset 0 1rpx 0 rgba(255,255,255,0.5);
  border: 1px solid rgba(255,255,255,0.4);
}
.stat-tag.rating { color: #f59e0b; display: flex; align-items: center; gap: 4rpx; }

.product-title {
  display: block; font-size: 38rpx; font-weight: 800;
  color: #1e293b; margin: 24rpx 0; line-height: 1.4;
}

.delivery-highlight {
  display: flex; align-items: center; gap: 30rpx;
  background: rgba(59, 130, 246, 0.06);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  padding: 20rpx; border-radius: 20rpx;
  border: 1px solid rgba(59, 130, 246, 0.1);
}
.dh-item { display: flex; align-items: center; gap: 10rpx; }
.dh-icon { font-size: 30rpx; }
.dh-text { font-size: 24rpx; font-weight: 700; color: #3b82f6; }
.dh-divider { width: 1px; height: 30rpx; background: rgba(59, 130, 246, 0.15); }

/* Journey Section */
.section-title {
  display: flex; align-items: center; gap: 12rpx; margin-bottom: 30rpx;
}
.title-bar { width: 8rpx; height: 32rpx; background: linear-gradient(180deg, #3b82f6, #6366f1); border-radius: 4rpx; box-shadow: 0 0 10rpx rgba(59,130,246,0.3); }
.section-title text { font-size: 30rpx; font-weight: 800; color: #1e293b; }

.journey-flow {
  display: flex; align-items: center; justify-content: space-between; padding: 40rpx 20rpx;
}
.node { display: flex; flex-direction: column; align-items: center; gap: 20rpx; position: relative; }
.node-dot-h { 
  width: 20rpx; height: 20rpx; border-radius: 50%; 
  background: rgba(203, 213, 225, 0.5); 
  transition: all 0.5s;
}
.node.active .node-dot-h { 
  background: #3b82f6; 
  box-shadow: 0 0 20rpx rgba(59, 130, 246, 0.6); 
  transform: scale(1.2);
}
.node.active .node-dot-h.finish { background: #10b981; box-shadow: 0 0 20rpx rgba(16, 185, 129, 0.6); }

.drone-box { position: relative; width: 60rpx; height: 60rpx; display: flex; align-items: center; justify-content: center; transition: all 0.5s; opacity: 0.4; filter: grayscale(1); }
.node.active .drone-box { opacity: 1; filter: grayscale(0); transform: scale(1.3); }
.drone-icon { font-size: 48rpx; animation: drone-hover 2s infinite ease-in-out; }
.drone-trail {
  position: absolute; width: 40rpx; height: 4rpx; background: linear-gradient(to right, rgba(59,130,246,0), rgba(59,130,246,0.6));
  right: 100%; top: 50%; transform: translateY(-50%);
  animation: trail-animate 1.5s infinite;
}

@keyframes drone-hover { 0%, 100% { transform: translateY(0) rotate(0); } 50% { transform: translateY(-10rpx) rotate(5deg); } }
@keyframes trail-animate { 0% { opacity: 1; width: 0; } 100% { opacity: 0; width: 100rpx; } }

.node-label { font-size: 22rpx; color: #94a3b8; font-weight: 600; transition: color 0.5s; }
.node.active .node-label { color: #1e293b; font-weight: 800; }

.node-line-h { flex: 1; height: 4rpx; background: rgba(203, 213, 225, 0.3); margin: 0 10rpx; margin-top: -40rpx; border-radius: 4rpx; position: relative; overflow: hidden; }
.node-line-h.dash { background: transparent; border-top: 4rpx dashed rgba(203, 213, 225, 0.5); }
.node-line-h.line-active::after {
  content: ''; position: absolute; inset: 0; background: #3b82f6; width: 0; animation: line-glow 1s forwards;
}
@keyframes line-glow { to { width: 100%; } }

/* Specs Grid */
.specs-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 30rpx; }
.spec-item { display: flex; flex-direction: column; gap: 6rpx; }
.spec-label { font-size: 22rpx; color: #94a3b8; font-weight: 500; }
.spec-val { font-size: 26rpx; color: #334155; font-weight: 700; }

/* Description */
.desc-content { font-size: 28rpx; color: #64748b; line-height: 1.8; }

/* Reviews */
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24rpx; }
.more-link { font-size: 22rpx; color: #94a3b8; }
.review-item { margin-bottom: 32rpx; }
.review-item:last-child { margin-bottom: 0; }
.user-info { display: flex; align-items: center; gap: 20rpx; margin-bottom: 16rpx; }
.user-avatar { width: 64rpx; height: 64rpx; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 24rpx; font-weight: 800; color: #1e293b; }
.user-meta { flex: 1; }
.user-name { font-size: 26rpx; font-weight: 700; color: #334155; }
.star-row { font-size: 18rpx; color: #e2e8f0; }
.star-row .yellow { color: #f59e0b; }
.review-date { font-size: 20rpx; color: #94a3b8; }
.review-text { font-size: 26rpx; color: #64748b; line-height: 1.6; padding-left: 84rpx; }

/* Action Bar (Glass) */
.action-bar-wrap {
  position: fixed; bottom: 40rpx; left: 30rpx; right: 30rpx; z-index: 1000;
}
.glass-pill {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(32px); -webkit-backdrop-filter: blur(32px);
  border: 1px solid rgba(255,255,255,0.6);
  border-radius: 60rpx;
  padding: 16rpx 24rpx;
  display: flex; align-items: center;
  box-shadow: 0 20rpx 48rpx rgba(100,120,160,0.12),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  position: relative; overflow: hidden;
}
.glass-pill::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}
.cart-entry {
  padding: 0 30rpx; display: flex; flex-direction: column; align-items: center; gap: 4rpx;
  border-right: 1px solid rgba(200,210,230,0.3);
}
.cart-icon-box { position: relative; }
.cart-icon-box .icon { font-size: 40rpx; }
.cart-icon-box .count {
  position: absolute; top: -4rpx; right: -12rpx;
  background: #f43f5e; color: #fff; font-size: 18rpx; font-weight: 800;
  padding: 2rpx 10rpx; border-radius: 20rpx; border: 2rpx solid rgba(255,255,255,0.8);
}
.cart-entry .label { font-size: 18rpx; color: #64748b; font-weight: 600; }

.btn-group { flex: 1; display: flex; gap: 16rpx; padding-left: 20rpx; }
.btn-item {
  flex: 1; height: 96rpx; border-radius: 100rpx !important;
  display: flex; align-items: center; justify-content: center;
  font-size: 26rpx; font-weight: 800; color: #fff;
  transition: all 0.3s var(--lg-bezier);
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,0.4);
}
.btn-item:active {
  transform: scale(0.96);
}
.add-cart { background: rgba(30, 41, 59, 0.75); }
.buy-now { background: rgba(59, 130, 246, 0.75); }
.btn-item.disabled {
  background: rgba(226,232,240,0.6);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  color: #94a3b8;
}

/* Skeletons */
.loading-state { padding: 40rpx; }
.skeleton-hero { width: 100%; height: 600rpx; background: rgba(226,232,240,0.5); border-radius: 40rpx; margin-bottom: 40rpx; }
.skeleton-card { width: 100%; height: 200rpx; background: rgba(226,232,240,0.5); border-radius: 32rpx; margin-bottom: 24rpx; }

.text-ellipsis-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; line-clamp: 2; }
</style>
