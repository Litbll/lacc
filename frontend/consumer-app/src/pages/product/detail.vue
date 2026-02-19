<template>
  <view class="detail-page" v-if="product">
    <!-- Product Image -->
    <view class="detail-img-wrap">
      <image :src="product.image_url || '/static/placeholder.png'" mode="aspectFill" class="detail-img" />
      <view class="soldout-overlay" v-if="product.stock <= 0">
        <text class="soldout-text">已售罄</text>
      </view>
    </view>

    <!-- Price & Name -->
    <view class="card detail-main">
      <view class="flex-between items-center">
        <text class="price" style="font-size:44rpx;">{{ product.price.toFixed(2) }}</text>
        <view class="flex items-center">
          <text class="text-sm text-secondary mr-sm">⭐{{ product.rating.toFixed(1) }}</text>
          <text class="text-sm text-secondary">已售{{ product.sales }}</text>
        </view>
      </view>
      <text class="detail-name">{{ product.name }}</text>
      <view class="detail-tags mt-sm">
        <text class="tag tag-cold" v-if="product.cold_chain_type === 'cold'">❄️ 冷藏配送</text>
        <text class="tag tag-frozen" v-if="product.cold_chain_type === 'frozen'">🧊 冷冻配送</text>
        <text class="tag" v-if="product.stock > 0 && product.stock <= 10" style="background:#FFF7E6;color:#D46B08;">
          仅剩{{ product.stock }}件
        </text>
      </view>
    </view>

    <!-- Info -->
    <view class="card">
      <view class="info-row">
        <text class="info-label">📦 库存</text>
        <text class="info-value">{{ product.stock > 0 ? product.stock + ' 件' : '暂时缺货' }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">🚁 配送</text>
        <text class="info-value">无人机冷链直达，预计30分钟</text>
      </view>
      <view class="divider" style="margin:16rpx 0;"></view>
      <view class="info-row">
        <text class="info-label">📝 描述</text>
      </view>
      <text class="detail-desc">{{ product.description || '暂无描述' }}</text>
    </view>

    <!-- Reviews -->
    <view class="card" v-if="reviews.length">
      <view class="flex-between mb-md">
        <text class="text-bold text-lg">💬 用户评价</text>
        <text class="text-sm text-secondary">查看全部 ›</text>
      </view>
      <view v-for="r in reviews" :key="r.id" class="review-item">
        <view class="flex-between">
          <text class="review-user">{{ r.user_name || '匿名用户' }}</text>
          <text class="text-sm text-secondary">{{ formatDate(r.created_at) }}</text>
        </view>
        <view class="review-stars">
          <text v-for="n in 5" :key="n">{{ n <= r.rating ? '⭐' : '☆' }}</text>
        </view>
        <text class="review-comment">{{ r.comment }}</text>
      </view>
    </view>

    <!-- Bottom Bar -->
    <view class="bottom-bar">
      <view class="bar-icon-group">
        <view class="bar-icon" @tap="goCart">
          <text style="font-size:40rpx;">🛒</text>
          <text class="bar-icon-text">购物车</text>
          <text class="badge" v-if="cartCount > 0">{{ cartCount > 99 ? '99+' : cartCount }}</text>
        </view>
      </view>
      <view class="bar-btns">
        <button
          class="btn btn-outline bar-btn"
          :class="{ 'btn-disabled': product.stock <= 0 }"
          @tap="addToCart"
        >加入购物车</button>
        <button
          class="btn btn-primary bar-btn"
          :class="{ 'btn-disabled': product.stock <= 0 }"
          @tap="buyNow"
        >立即购买</button>
      </view>
    </view>

    <view style="height: 160rpx;"></view>
  </view>
  <!-- Skeleton -->
  <view class="page-container" v-else>
    <view class="skeleton" style="width:100%;height:600rpx;margin-bottom:24rpx;"></view>
    <view class="skeleton" style="width:60%;height:44rpx;margin-bottom:16rpx;"></view>
    <view class="skeleton" style="width:80%;height:36rpx;margin-bottom:16rpx;"></view>
    <view class="skeleton" style="width:40%;height:36rpx;"></view>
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

const cartCount = computed(() => cartStore.totalCount)

onLoad((query: any) => {
  productId.value = Number(query?.id || 0)
  loadProduct()
})

async function loadProduct() {
  try {
    const res: any = await request({ url: `/products/${productId.value}` })
    product.value = res?.data
    // Load reviews
    try {
      const rRes: any = await request({ url: `/feedback/public?product_id=${productId.value}&limit=3`, showError: false })
      reviews.value = rRes?.data || []
    } catch { reviews.value = [] }
  } catch {
    uni.showToast({ title: '商品不存在', icon: 'none' })
  }
}

async function addToCart() {
  if (!product.value || product.value.stock <= 0) return
  if (!userStore.requireLogin()) return
  await cartStore.addToCart(product.value.id)
}

function buyNow() {
  if (!product.value || product.value.stock <= 0) return
  if (!userStore.requireLogin()) return
  // Add to cart then navigate
  cartStore.addToCart(product.value.id).then(() => {
    uni.switchTab({ url: '/pages/cart/cart' })
  })
}

function goCart() {
  uni.switchTab({ url: '/pages/cart/cart' })
}

function formatDate(d: string) {
  if (!d) return ''
  return d.substring(0, 10)
}
</script>

<style scoped>
.detail-page { background: var(--color-bg); min-height: 100vh; }
.detail-img-wrap { position: relative; width: 100%; height: 600rpx; }
.detail-img { width: 100%; height: 100%; }
.detail-main { margin-top: -20rpx; position: relative; border-radius: 24rpx 24rpx 16rpx 16rpx; }
.detail-name { font-size: 32rpx; font-weight: 600; margin-top: 16rpx; line-height: 1.4; }
.detail-tags { display: flex; gap: 12rpx; flex-wrap: wrap; }
.info-row { display: flex; align-items: center; margin-bottom: 12rpx; }
.info-label { font-size: 26rpx; color: var(--color-text-secondary); width: 130rpx; }
.info-value { font-size: 26rpx; color: var(--color-text); flex: 1; }
.detail-desc { font-size: 26rpx; color: var(--color-text-secondary); line-height: 1.8; margin-top: 8rpx; }

.review-item { padding: 16rpx 0; border-bottom: 1rpx solid var(--color-divider); }
.review-item:last-child { border-bottom: none; }
.review-user { font-size: 26rpx; font-weight: 500; }
.review-stars { margin: 4rpx 0; font-size: 20rpx; }
.review-comment { font-size: 26rpx; color: var(--color-text-secondary); line-height: 1.6; }

/* Bottom bar */
.bar-icon-group { display: flex; margin-right: 16rpx; }
.bar-icon {
  position: relative; display: flex; flex-direction: column;
  align-items: center; padding: 0 20rpx;
}
.bar-icon-text { font-size: 20rpx; color: var(--color-text-secondary); }
.bar-btns { flex: 1; display: flex; gap: 12rpx; }
.bar-btn { flex: 1; height: 76rpx; font-size: 28rpx; border-radius: 38rpx; }
</style>
