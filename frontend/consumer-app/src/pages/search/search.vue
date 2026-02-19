<template>
  <view class="search-page">
    <!-- Search Bar -->
    <view class="search-bar">
      <view class="search-input-wrap">
        <text class="search-icon">🔍</text>
        <input
          v-model="keyword"
          class="search-input"
          placeholder="搜索商品..."
          focus
          confirm-type="search"
          @confirm="doSearch"
        />
        <text v-if="keyword" class="search-clear" @tap="keyword = ''">✕</text>
      </view>
      <text class="search-cancel" @tap="goBack">取消</text>
    </view>

    <!-- Before Search: History + Hot -->
    <view v-if="!searched" class="page-container">
      <view v-if="history.length" class="mb-lg">
        <view class="flex-between mb-sm">
          <text class="text-bold">🕐 搜索历史</text>
          <text class="text-sm text-secondary" @tap="clearHistory">清空</text>
        </view>
        <view class="tag-list">
          <text v-for="(h, i) in history" :key="i" class="history-tag" @tap="keyword = h; doSearch()">{{ h }}</text>
        </view>
      </view>

      <view v-if="hotKeywords.length">
        <text class="text-bold mb-sm" style="display:block;">🔥 热门搜索</text>
        <view class="tag-list">
          <text v-for="(h, i) in hotKeywords" :key="i" class="hot-tag" @tap="keyword = h; doSearch()">{{ h }}</text>
        </view>
      </view>
    </view>

    <!-- Search Results -->
    <scroll-view v-if="searched" scroll-y class="result-scroll" @scrolltolower="loadMore">
      <view class="sort-row">
        <text
          v-for="s in sortOptions"
          :key="s.value"
          class="sort-chip"
          :class="{ active: currentSort === s.value }"
          @tap="changeSort(s.value)"
        >{{ s.label }}</text>
      </view>

      <view class="product-grid">
        <view
          v-for="p in results"
          :key="p.id"
          class="product-card"
          @tap="goProduct(p.id)"
        >
          <view class="product-img-wrap">
            <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="product-img" lazy-load />
            <view class="soldout-overlay" v-if="p.stock <= 0">
              <text class="soldout-text">已售罄</text>
            </view>
          </view>
          <view class="product-info">
            <text class="product-name text-ellipsis-2">{{ p.name }}</text>
            <view class="flex-between items-end mt-sm">
              <text class="price">{{ p.price.toFixed(2) }}</text>
              <text class="text-sm text-secondary">已售{{ p.sales }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="empty-state" v-if="!loading && !results.length && searched">
        <text style="font-size:64rpx;">🔍</text>
        <text class="empty-text">暂无相关商品</text>
      </view>

      <view class="load-status" v-if="results.length">
        <text class="text-sm text-secondary">{{ noMore ? '— 没有更多了 —' : '加载中...' }}</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { request } from '../../utils/request'

const keyword = ref('')
const searched = ref(false)
const results = ref<any[]>([])
const loading = ref(false)
const noMore = ref(false)
const currentSort = ref('')
const offset = ref(0)
const limit = 20
const history = ref<string[]>([])
const hotKeywords = ref<string[]>([])

const sortOptions = [
  { label: '综合', value: '' },
  { label: '销量', value: 'sales' },
  { label: '价格', value: 'price' },
  { label: '评分', value: 'rating' },
]

onMounted(() => {
  history.value = JSON.parse(uni.getStorageSync('search_history') || '[]')
  loadHot()
})

async function loadHot() {
  try {
    const res: any = await request({ url: '/products/list?sort=sales&limit=8', showError: false })
    hotKeywords.value = (res?.data || []).map((p: any) => p.name).slice(0, 8)
  } catch {}
}

async function doSearch() {
  if (!keyword.value.trim()) return
  searched.value = true
  offset.value = 0
  noMore.value = false
  results.value = []
  saveHistory(keyword.value.trim())
  await loadResults()
}

async function loadResults() {
  loading.value = true
  try {
    let url = `/products/list?search=${encodeURIComponent(keyword.value)}&limit=${limit}&offset=${offset.value}`
    if (currentSort.value) url += `&sort=${currentSort.value}`
    const res: any = await request({ url })
    const data = res?.data || []
    if (offset.value === 0) results.value = data
    else results.value.push(...data)
    offset.value += data.length
    noMore.value = data.length < limit
  } catch {} finally {
    loading.value = false
  }
}

function loadMore() { if (!noMore.value && !loading.value) loadResults() }
function changeSort(s: string) { currentSort.value = s; offset.value = 0; noMore.value = false; results.value = []; loadResults() }

function saveHistory(kw: string) {
  let h = history.value.filter((i) => i !== kw)
  h.unshift(kw)
  if (h.length > 10) h = h.slice(0, 10)
  history.value = h
  uni.setStorageSync('search_history', JSON.stringify(h))
}

function clearHistory() {
  history.value = []
  uni.removeStorageSync('search_history')
}

function goProduct(id: number) { uni.navigateTo({ url: `/pages/product/detail?id=${id}` }) }
function goBack() { uni.navigateBack() }
</script>

<style scoped>
.search-page { min-height: 100vh; background: var(--color-bg); }

.search-bar {
  display: flex; align-items: center;
  padding: 16rpx 24rpx; background: var(--color-card);
  position: sticky; top: 0; z-index: 50;
}
.search-input-wrap {
  flex: 1; display: flex; align-items: center;
  height: 64rpx; padding: 0 20rpx;
  background: var(--color-bg);
  border-radius: 32rpx;
}
.search-icon { font-size: 28rpx; margin-right: 8rpx; }
.search-input { flex: 1; font-size: 28rpx; height: 64rpx; }
.search-clear { font-size: 28rpx; color: var(--color-text-secondary); padding: 0 8rpx; }
.search-cancel { font-size: 28rpx; color: var(--color-primary); margin-left: 16rpx; }

.tag-list { display: flex; flex-wrap: wrap; gap: 12rpx; }
.history-tag, .hot-tag {
  padding: 10rpx 24rpx; border-radius: 24rpx;
  font-size: 24rpx; background: var(--color-card);
  color: var(--color-text); box-shadow: var(--shadow-sm);
}
.hot-tag { background: #FFF7ED; color: #D46B08; }

.result-scroll { height: calc(100vh - 96rpx); }
.sort-row { display: flex; padding: 16rpx 24rpx; }
.sort-chip {
  padding: 8rpx 24rpx; margin-right: 12rpx;
  font-size: 24rpx; border-radius: 24rpx;
  background: var(--color-card); color: var(--color-text-secondary);
}
.sort-chip.active { background: var(--color-primary); color: #fff; font-weight: 600; }

.product-grid { display: flex; flex-wrap: wrap; padding: 0 16rpx; }
.product-card {
  width: calc(50% - 16rpx); margin: 0 8rpx 16rpx;
  background: var(--color-card); border-radius: 16rpx;
  overflow: hidden; box-shadow: var(--shadow-sm);
}
.product-img-wrap { position: relative; width: 100%; height: 320rpx; }
.product-img { width: 100%; height: 100%; }
.product-info { padding: 12rpx 16rpx 16rpx; }
.product-name { font-size: 26rpx; font-weight: 500; line-height: 1.4; }
.load-status { text-align: center; padding: 24rpx; }
</style>
