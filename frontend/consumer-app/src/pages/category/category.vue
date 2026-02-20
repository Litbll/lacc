<template>
  <view class="category-page lg-page">
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>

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
              class="lg-card product-card"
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
                  <text v-if="p.cold_chain_type === 'cold'" class="lg-tag lg-tag-blue">❄️冷藏</text>
                  <text v-else class="lg-tag lg-tag-purple">🧊冷冻</text>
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
                    <text class="price-integer">{{ Math.floor(p.is_promotion ? p.promotion_price : p.price) }}</text>
                    <text class="price-decimal">.{{ ((p.is_promotion ? p.promotion_price : p.price) % 1).toFixed(2).split('.')[1] || '00' }}</text>
                    <text class="old-price" v-if="p.is_promotion">¥{{ p.price }}</text>
                  </view>
                  
                  <view class="lg-btn lg-btn-primary lg-btn-sm action-btn" v-if="p.stock > 0" @tap.stop="quickAdd(p)">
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
            <button class="lg-btn lg-btn-primary empty-btn" @tap="onRefresh">重试加载</button>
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
  const pages = getCurrentPages()
  const page = pages[pages.length - 1]
  const options = (page as any).options

  try {
    const res: any = await request({ url: '/products/categories' })
    const cats = res?.data || []
    categories.value = [
      { code: 'promotion', name: ' 🔥 促销商品' },
      ...cats
    ]
    
    if (options && options.type === 'promotion') {
      selectCategory('promotion')
    } else if (categories.value.length > 1) {
      selectCategory(categories.value[1].code)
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
    let url = activeCat.value === 'promotion' 
      ? '/products/promotions' 
      : `/products/list?category=${activeCat.value}&limit=${limit}&offset=${offset.value}`
    
    if (activeCat.value !== 'promotion' && currentSort.value) url += `&sort=${currentSort.value}`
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
  overflow: hidden;
}

.category-layout {
  flex: 1;
  display: flex;
  height: 0;
  position: relative; z-index: 10;
}

/* --- Left Menu (Glass Sidebar) --- */
.cat-menu {
  width: 170rpx;
  background: rgba(255,255,255,0.15);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-right: 1px solid rgba(255,255,255,0.15);
}

.cat-menu-item {
  position: relative;
  padding: 40rpx 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s var(--lg-bezier);
}

.cat-menu-item .cat-name {
  font-size: 26rpx;
  color: #475569;
  transition: all 0.2s ease;
  font-weight: 600;
}

.cat-menu-item .active-bar {
  position: absolute;
  left: 0;
  top: 25%;
  bottom: 25%;
  width: 8rpx;
  background: linear-gradient(180deg, #3b82f6, #6366f1);
  border-radius: 0 8rpx 8rpx 0;
  opacity: 0;
  transform: translateX(-10rpx);
  transition: all 0.4s var(--lg-bezier);
  box-shadow: 0 0 16rpx rgba(59, 130, 246, 0.4);
}

.cat-menu-item.active {
  background: rgba(255,255,255,0.4);
}

.cat-menu-item.active .cat-name {
  color: #3b82f6;
  font-weight: 800;
  transform: scale(1.1);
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
  background: rgba(255,255,255,0.3);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  padding: 24rpx 0;
  border-bottom: 1px solid rgba(255,255,255,0.2);
  z-index: 10;
}

.sort-item {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
}

.sort-item .sort-label {
  font-size: 26rpx;
  color: #64748b;
  font-weight: 600;
}

.sort-item .sort-icons .dot {
  width: 10rpx;
  height: 10rpx;
  background: #cbd5e1;
  border-radius: 50%;
}

.sort-item .sort-icons .dot.highlight {
  background: #3b82f6;
  box-shadow: 0 0 12rpx rgba(59, 130, 246, 0.4);
}

.sort-item.active .sort-label {
  color: #1e293b;
  font-weight: 800;
}

.cat-products {
  flex: 1;
  padding: 24rpx;
}

.product-grid {
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.product-card {
  display: flex;
  padding: 16rpx;
  transition: all 0.3s var(--lg-bezier);
}

.card-image-wrap {
  position: relative;
  width: 190rpx;
  height: 190rpx;
  border-radius: 20rpx;
  overflow: hidden;
  flex-shrink: 0;
  background: #f1f5f9;
}

.card-image-wrap .card-image {
  width: 100%;
  height: 100%;
}

.card-image-wrap .soldout-mask {
  position: absolute;
  inset: 0;
  background: rgba(0,0,0,0.3);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
}

.card-image-wrap .soldout-mask .mask-content {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.card-image-wrap .soldout-mask .mask-content .mask-icon { font-size: 44rpx; }
.card-image-wrap .soldout-mask .mask-content .mask-text { color: #fff; font-size: 22rpx; font-weight: 800; margin-top: 4rpx; }

.card-image-wrap .cold-chain-badge {
  position: absolute;
  top: 8rpx;
  left: 8rpx;
}

.card-info {
  flex: 1;
  padding: 0 0 0 24rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.card-info .info-top .product-title {
  font-size: 28rpx;
  color: #1e293b;
  font-weight: 800;
  line-height: 1.5;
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
  background: rgba(255,255,255,0.4);
  padding: 2rpx 12rpx;
  border-radius: 8rpx;
}

.card-info .info-top .product-stats .stat-item .stat-label,
.card-info .info-top .product-stats .stat-item .stat-icon { font-size: 20rpx; color: #94a3b8; }
.card-info .info-top .product-stats .stat-item .stat-val { font-size: 22rpx; color: #64748b; font-weight: 700; }
.card-info .info-top .product-stats .stat-item.rating .stat-icon { color: #f59e0b; }

.card-info .info-bottom {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}

.card-info .info-bottom .price-box {
  color: #f43f5e;
}

.card-info .info-bottom .price-box .currency { font-size: 24rpx; font-weight: 800; }
.card-info .info-bottom .price-box .price-integer { font-size: 40rpx; font-weight: 900; }
.card-info .info-bottom .price-box .price-decimal { font-size: 26rpx; font-weight: 800; }
.card-info .info-bottom .price-box .old-price {
  font-size: 22rpx; color: #94a3b8; text-decoration: line-through; margin-left: 12rpx; font-weight: 600;
}

.card-info .info-bottom .action-btn {
  width: 60rpx;
  height: 60rpx;
  padding: 0;
}
.card-info .info-bottom .action-btn .plus { font-size: 40rpx; font-weight: 800; color: #fff; }

/* --- Utils --- */
.load-status {
  padding: 40rpx 0;
  text-align: center;
}

.load-status .load-text { font-size: 22rpx; color: #94a3b8; letter-spacing: 2rpx; font-weight: 600; }

.empty-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 140rpx;
}

.empty-wrap .empty-icon { font-size: 140rpx; opacity: 0.3; }
.empty-wrap .empty-msg { font-size: 28rpx; color: #94a3b8; margin: 32rpx 0 48rpx; font-weight: 600; }
.empty-wrap .empty-btn {
  padding: 0 60rpx;
}

.safe-area-bottom {
  height: calc(env(safe-area-inset-bottom) + 120rpx);
}

.text-ellipsis-2 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
  line-clamp: 2;
}
</style>
