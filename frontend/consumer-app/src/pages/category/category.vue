<template>
  <view class="category-page">
    <view class="category-layout">
      <!-- Left Menu -->
      <scroll-view scroll-y class="cat-menu">
        <view
          v-for="cat in categories"
          :key="cat.code"
          class="cat-menu-item"
          :class="{ active: activeCat === cat.code }"
          @tap="selectCategory(cat.code)"
        >
          <text>{{ cat.name }}</text>
        </view>
      </scroll-view>

      <!-- Right Products -->
      <scroll-view
        scroll-y
        class="cat-products"
        @scrolltolower="loadMore"
        refresher-enabled
        :refresher-triggered="refreshing"
        @refresherrefresh="onRefresh"
      >
        <!-- Sort -->
        <view class="sort-row">
          <text
            v-for="s in sortOptions"
            :key="s.value"
            class="sort-chip"
            :class="{ active: currentSort === s.value }"
            @tap="changeSort(s.value)"
          >{{ s.label }}</text>
        </view>

        <view class="product-list">
          <view
            v-for="p in products"
            :key="p.id"
            class="product-row"
            @tap="goProduct(p.id)"
          >
            <view class="product-row-img-wrap">
              <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="product-row-img" lazy-load />
              <view class="soldout-overlay" v-if="p.stock <= 0">
                <text class="soldout-text">售罄</text>
              </view>
            </view>
            <view class="product-row-info">
              <text class="product-row-name text-ellipsis-2">{{ p.name }}</text>
              <view class="product-row-meta">
                <text class="tag tag-cold" v-if="p.cold_chain_type === 'cold'">❄️冷藏</text>
                <text class="tag tag-frozen" v-if="p.cold_chain_type === 'frozen'">🧊冷冻</text>
              </view>
              <view class="flex-between items-end">
                <text class="price">{{ p.price.toFixed(2) }}</text>
                <view class="add-cart-mini" v-if="p.stock > 0" @tap.stop="quickAdd(p)">
                  <text>+</text>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view class="load-status" v-if="products.length">
          <text class="text-sm text-secondary">{{ noMore ? '— 没有更多了 —' : '加载中...' }}</text>
        </view>
        <view class="empty-state" v-if="!loading && !products.length">
          <text style="font-size:64rpx;">📦</text>
          <text class="empty-text">该分类暂无商品</text>
        </view>
        <view style="height: 20rpx;"></view>
      </scroll-view>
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
  const res: any = await request({ url: '/products/categories' })
  categories.value = res?.data || []
  if (categories.value.length) {
    selectCategory(categories.value[0].code)
  }
})

function selectCategory(code: string) {
  activeCat.value = code
  offset.value = 0
  noMore.value = false
  products.value = []
  loadProducts()
}

async function loadProducts() {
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
  } catch {} finally {
    loading.value = false
    refreshing.value = false
  }
}

function loadMore() { if (!noMore.value && !loading.value) loadProducts() }
function onRefresh() { refreshing.value = true; offset.value = 0; noMore.value = false; loadProducts() }
function changeSort(s: string) { currentSort.value = s; offset.value = 0; noMore.value = false; products.value = []; loadProducts() }

async function quickAdd(p: any) {
  if (!userStore.requireLogin()) return
  await cartStore.addToCart(p.id)
}
function goProduct(id: number) { uni.navigateTo({ url: `/pages/product/detail?id=${id}` }) }
</script>

<style scoped>
.category-page { height: 100vh; background: var(--color-bg); }
.category-layout { display: flex; height: 100%; }
.cat-menu {
  width: 180rpx; background: var(--color-card);
  border-right: 1rpx solid var(--color-divider);
}
.cat-menu-item {
  padding: 28rpx 20rpx;
  font-size: 26rpx; color: var(--color-text-secondary);
  text-align: center;
  border-left: 4rpx solid transparent;
}
.cat-menu-item.active {
  color: var(--color-primary);
  font-weight: 600;
  background: var(--color-bg);
  border-left-color: var(--color-primary);
}
.cat-products { flex: 1; padding: 0 16rpx; }

.sort-row { display: flex; padding: 16rpx 0; }
.sort-chip {
  padding: 6rpx 20rpx; margin-right: 12rpx;
  font-size: 22rpx; border-radius: 20rpx;
  background: var(--color-card); color: var(--color-text-secondary);
}
.sort-chip.active { background: var(--color-primary); color: #fff; font-weight: 600; }

.product-row {
  display: flex; background: var(--color-card);
  border-radius: 16rpx; margin-bottom: 12rpx;
  overflow: hidden; box-shadow: var(--shadow-sm);
}
.product-row-img-wrap { position: relative; width: 200rpx; height: 200rpx; flex-shrink: 0; }
.product-row-img { width: 100%; height: 100%; }
.product-row-info { flex: 1; padding: 16rpx; display: flex; flex-direction: column; justify-content: space-between; }
.product-row-name { font-size: 26rpx; font-weight: 500; line-height: 1.4; }
.product-row-meta { margin-top: 8rpx; }
.add-cart-mini {
  width: 40rpx; height: 40rpx; border-radius: 50%;
  background: var(--color-primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-size: 24rpx; font-weight: 700;
}
.load-status { text-align: center; padding: 24rpx 0; }
</style>
