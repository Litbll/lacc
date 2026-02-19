<template>
  <view class="category-page">
    <view class="category-layout">
      <!-- Left Menu: Sidebar -->
      <scroll-view scroll-y class="cat-menu" show-scrollbar="false">
        <view
          v-for="cat in categories"
          :key="cat.code"
          class="cat-menu-item"
          :class="{ active: activeCat === cat.code }"
          @tap="selectCategory(cat.code)"
        >
          <view class="active-bar"></view>
          <text class="cat-name">{{ cat.name }}</text>
        </view>
        <view class="safe-area-bottom"></view>
      </scroll-view>

      <!-- Right Products Area -->
      <view class="content-area">
        <!-- Sort Bar: Sticky -->
        <view class="sort-sticky-bar">
          <view 
            v-for="s in sortOptions" 
            :key="s.value"
            class="sort-item"
            :class="{ active: currentSort === s.value }"
            @tap="changeSort(s.value)"
          >
            <text class="sort-label">{{ s.label }}</text>
            <view class="sort-icons" v-if="s.value === 'price' || s.value === 'sales'">
              <text class="dot" :class="{ highlight: currentSort === s.value }"></text>
            </view>
          </view>
        </view>

        <scroll-view
          scroll-y
          class="cat-products"
          @scrolltolower="loadMore"
          refresher-enabled
          :refresher-triggered="refreshing"
          @refresherrefresh="onRefresh"
          show-scrollbar="false"
        >
          <view class="product-grid">
            <view
              v-for="p in products"
              :key="p.id"
              class="product-card"
              @tap="goProduct(p.id)"
            >
              <view class="card-image-wrap">
                <image 
                  :src="p.image_url || '/static/placeholder.png'" 
                  mode="aspectFill" 
                  class="card-image" 
                  lazy-load 
                />
                <view class="soldout-mask" v-if="p.stock <= 0">
                  <view class="mask-content">
                    <text class="mask-icon">🚫</text>
                    <text class="mask-text">补货中</text>
                  </view>
                </view>
                <view class="cold-chain-badge" v-if="p.cold_chain_type">
                  <text v-if="p.cold_chain_type === 'cold'" class="badge-cold">❄️冷藏</text>
                  <text v-else class="badge-frozen">🧊冷冻</text>
                </view>
              </view>

              <view class="card-info">
                <view class="info-top">
                  <text class="product-title text-ellipsis-2">{{ p.name }}</text>
                  <view class="product-stats">
                    <view class="stat-item sales">
                      <text class="stat-label">已售</text>
                      <text class="stat-val">{{ p.sales || 0 }}</text>
                    </view>
                    <view class="stat-item rating">
                      <text class="stat-icon">⭐</text>
                      <text class="stat-val">{{ p.rating?.toFixed(1) || '5.0' }}</text>
                    </view>
                  </view>
                </view>

                <view class="info-bottom">
                  <view class="price-box">
                    <text class="currency">¥</text>
                    <text class="price-integer">{{ Math.floor(p.price) }}</text>
                    <text class="price-decimal">.{{ (p.price % 1).toFixed(2).split('.')[1] || '00' }}</text>
                  </view>
                  
                  <view class="action-btn" v-if="p.stock > 0" @tap.stop="quickAdd(p)">
                    <text class="plus">+</text>
                  </view>
                </view>
              </view>
            </view>
          </view>

          <!-- Loading States -->
          <view class="load-status" v-if="products.length">
            <text class="load-text">{{ noMore ? '— 已触达底线 —' : '正在努力加载...' }}</text>
          </view>
          
          <!-- Empty State -->
          <view class="empty-wrap" v-if="!loading && !products.length">
            <text class="empty-icon">📦</text>
            <text class="empty-msg">当前分类暂无商品</text>
            <button class="empty-btn" @tap="onRefresh">重试加载</button>
          </view>
          
          <view class="safe-area-bottom"></view>
        </scroll-view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { request } from '../../utils/request'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()
const categories = ref<any[]>([])
const products = ref<any[]>([])
const activeCat = ref('')
const currentSort = ref('')
const loading = ref(false)
const refreshing = ref(false)
const noMore = ref(false)
const offset = ref(0)
const limit = 20

const sortOptions = [
  { label: '综合', value: '' },
  { label: '销量', value: 'sales' },
  { label: '价格', value: 'price' },
  { label: '评分', value: 'rating' },
]

onMounted(async () => {
  try {
    const res: any = await request({ url: '/products/categories' })
    categories.value = res?.data || []
    if (categories.value.length) {
      selectCategory(categories.value[0].code)
    }
  } catch (err) {
    console.error('Fetch categories failed', err)
  }
})

function selectCategory(code: string) {
  if (activeCat.value === code) return
  activeCat.value = code
  offset.value = 0
  noMore.value = false
  products.value = []
  loadProducts()
}

async function loadProducts() {
  if (loading.value) return
  loading.value = true
  try {
    let url = `/products/list?category=${activeCat.value}&limit=${limit}&offset=${offset.value}`
    if (currentSort.value) url += `&sort=${currentSort.value}`
    const res: any = await request({ url })
    const data = res?.data || []
    
    if (offset.value === 0) products.value = data
    else products.value.push(...data)
    
    offset.value += data.length
    noMore.value = data.length < limit
  } catch (err) {
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
    refreshing.value = false
  }
}

function loadMore() {
  if (!noMore.value && !loading.value) loadProducts()
}

function onRefresh() {
  refreshing.value = true
  offset.value = 0
  noMore.value = false
  loadProducts()
}

function changeSort(s: string) {
  if (currentSort.value === s && s !== 'price') return
  currentSort.value = s
  offset.value = 0
  noMore.value = false
  products.value = []
  loadProducts()
}

async function quickAdd(p: any) {
  if (!userStore.requireLogin()) return
  try {
    await cartStore.addToCart(p.id)
    uni.showToast({ title: '已加入购物车', icon: 'success', duration: 800 })
  } catch (err) {
    uni.showToast({ title: '加入失败', icon: 'none' })
  }
}

function goProduct(id: number) {
  uni.navigateTo({ url: `/pages/product/detail?id=${id}` })
}
</script>

<style scoped>
.category-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f8f9fa;
  overflow: hidden;
}

.category-layout {
  flex: 1;
  display: flex;
  height: 0;
}

/* --- Left Menu --- */
.cat-menu {
  width: 170rpx;
  background: #fff;
  border-right: 1px solid #f0f0f0;
}

.cat-menu-item {
  position: relative;
  padding: 32rpx 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.cat-menu-item .cat-name {
  font-size: 26rpx;
  color: #666;
  transition: all 0.2s ease;
}

.cat-menu-item .active-bar {
  position: absolute;
  left: 0;
  top: 35%;
  bottom: 35%;
  width: 6rpx;
  background: #1296db;
  border-radius: 0 4rpx 4rpx 0;
  opacity: 0;
  transform: translateX(-10rpx);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.cat-menu-item.active {
  background: #f8fbff;
}

.cat-menu-item.active .cat-name {
  color: #1296db;
  font-weight: 700;
  transform: scale(1.05);
}

.cat-menu-item.active .active-bar {
  opacity: 1;
  transform: translateX(0);
}

/* --- Right Content --- */
.content-area {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.sort-sticky-bar {
  display: flex;
  background: #fff;
  padding: 20rpx 0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.02);
  z-index: 10;
}

.sort-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.sort-item .sort-label {
  font-size: 24rpx;
  color: #777;
}

.sort-item .sort-icons .dot {
  width: 8rpx;
  height: 8rpx;
  background: #ddd;
  border-radius: 50%;
}

.sort-item .sort-icons .dot.highlight {
  background: #1296db;
}

.sort-item.active .sort-label {
  color: #333;
  font-weight: 700;
}

.cat-products {
  flex: 1;
  padding: 16rpx;
}

.product-grid {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.product-card {
  display: flex;
  background: #fff;
  border-radius: 20rpx;
  overflow: hidden;
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.03);
  padding: 12rpx;
  transition: transform 0.2s ease;
}

.product-card:active {
  transform: scale(0.98);
}

.card-image-wrap {
  position: relative;
  width: 200rpx;
  height: 200rpx;
  border-radius: 16rpx;
  overflow: hidden;
  flex-shrink: 0;
}

.card-image-wrap .card-image {
  width: 100%;
  height: 100%;
}

.card-image-wrap .soldout-mask {
  position: absolute;
  inset: 0;
  background: rgba(100,100,100,0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(2px);
}

.card-image-wrap .soldout-mask .mask-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.card-image-wrap .soldout-mask .mask-content .mask-icon { font-size: 40rpx; }
.card-image-wrap .soldout-mask .mask-content .mask-text { color: #fff; font-size: 20rpx; font-weight: 700; margin-top: 4rpx; }

.card-image-wrap .cold-chain-badge {
  position: absolute;
  top: 8rpx;
  left: 8rpx;
}

.card-image-wrap .cold-chain-badge text {
  font-size: 18rpx;
  padding: 4rpx 10rpx;
  border-radius: 8rpx;
  backdrop-filter: blur(4px);
}

.card-image-wrap .cold-chain-badge .badge-cold { background: rgba(0, 242, 255, 0.15); color: #008fa0; border: 1px solid rgba(0, 242, 255, 0.2); }
.card-image-wrap .cold-chain-badge .badge-frozen { background: rgba(0, 112, 255, 0.15); color: #004fb0; border: 1px solid rgba(0, 112, 255, 0.2); }

.card-info {
  flex: 1;
  padding: 8rpx 16rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.card-info .info-top .product-title {
  font-size: 28rpx;
  color: #333;
  font-weight: 600;
  line-height: 1.4;
}

.card-info .info-top .product-stats {
  display: flex;
  gap: 16rpx;
  margin-top: 12rpx;
}

.card-info .info-top .product-stats .stat-item {
  display: flex;
  align-items: center;
  gap: 4rpx;
  background: #f8fafc;
  padding: 2rpx 12rpx;
  border-radius: 8rpx;
}

.card-info .info-top .product-stats .stat-item .stat-label, 
.card-info .info-top .product-stats .stat-item .stat-icon { font-size: 18rpx; color: #94a3b8; }
.card-info .info-top .product-stats .stat-item .stat-val { font-size: 20rpx; color: #64748b; font-weight: 700; }
.card-info .info-top .product-stats .stat-item.rating .stat-icon { color: #f59e0b; }

.card-info .info-bottom {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.card-info .info-bottom .price-box {
  color: #ff4d4f;
}

.card-info .info-bottom .price-box .currency { font-size: 22rpx; font-weight: 700; }
.card-info .info-bottom .price-box .price-integer { font-size: 38rpx; font-weight: 800; }
.card-info .info-bottom .price-box .price-decimal { font-size: 24rpx; font-weight: 700; }

.card-info .info-bottom .action-btn {
  width: 52rpx;
  height: 52rpx;
  border-radius: 16rpx;
  background: linear-gradient(135deg, #1296db, #0a7cc0);
  box-shadow: 0 4rpx 10rpx rgba(18, 150, 219, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.1s ease;
}

.card-info .info-bottom .action-btn:active { transform: scale(0.9); }
.card-info .info-bottom .action-btn .plus { color: #fff; font-size: 32rpx; font-weight: 700; }

/* --- Utils --- */
.load-status {
  padding: 40rpx 0;
  text-align: center;
}

.load-status .load-text { font-size: 22rpx; color: #cbd5e1; letter-spacing: 2rpx; }

.empty-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 140rpx;
}

.empty-wrap .empty-icon { font-size: 120rpx; opacity: 0.5; }
.empty-wrap .empty-msg { font-size: 26rpx; color: #94a3b8; margin: 24rpx 0 40rpx; }
.empty-wrap .empty-btn {
  background: #fff;
  border: 1px solid #e2e8f0;
  font-size: 24rpx;
  color: #64748b;
  border-radius: 40rpx;
  padding: 0 40rpx;
}

.empty-wrap .empty-btn::after { border: none; }

.safe-area-bottom {
  height: calc(env(safe-area-inset-bottom) + 120rpx);
}

.text-ellipsis-2 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
}
</style>
