<template>
  <view class="search-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Professional Search Bar -->
    <view class="search-header-glass">
      <view class="search-box-wrap">
        <text class="s-icon">🔍</text>
        <input
          v-model="keyword"
          class="s-input"
          placeholder="搜索您心仪的新鲜食材..."
          placeholder-class="p-class"
          focus
          confirm-type="search"
          @confirm="doSearch"
        />
        <view v-if="keyword" class="s-clear" @tap="keyword = ''">✕</view>
      </view>
      <text class="s-cancel" @tap="goBack">取消</text>
    </view>

    <!-- History & Hot (Before Search) -->
    <view v-if="!searched" class="pre-search-sect">
      <!-- History -->
      <view class="section-box" v-if="history.length">
        <view class="sec-head">
          <text class="sec-title">搜索历史</text>
          <text class="sec-clear" @tap="clearHistory">🧩 清空</text>
        </view>
        <view class="tag-cloud">
          <view v-for="(h, i) in history" :key="i" class="glass-tag" @tap="quickSearch(h)">{{ h }}</view>
        </view>
      </view>

      <!-- Hot -->
      <view class="section-box mt-xl">
        <view class="sec-head">
          <text class="sec-title">发现新鲜</text>
          <text class="sec-tip">HOT</text>
        </view>
        <view class="tag-cloud">
          <view v-for="(h, i) in hotKeywords" :key="i" class="glass-tag hot" @tap="quickSearch(h)">
            <text class="h-spark" v-if="i < 3">✨</text>
            <text>{{ h }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Search Results -->
    <scroll-view v-else scroll-y class="result-scroll" @scrolltolower="loadMore" show-scrollbar="false">
      <!-- Sorting -->
      <view class="sort-bar-glass">
        <view
          v-for="s in sortOptions"
          :key="s.value"
          class="sort-item"
          :class="{ active: currentSort === s.value }"
          @tap="changeSort(s.value)"
        >
          <text>{{ s.label }}</text>
          <view class="s-dot" v-if="currentSort === s.value"></view>
        </view>
      </view>

      <view class="result-list">
        <view
          v-for="p in results"
          :key="p.id"
          class="result-card-glass"
          @tap="goProduct(p.id)"
        >
          <view class="p-img-box">
            <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="p-img" lazy-load />
            <view class="stock-tag" v-if="p.stock <= 5 && p.stock > 0">库存紧张</view>
            <view class="sold-overlay" v-if="p.stock <= 0">
              <text>已罄</text>
            </view>
          </view>
          <view class="p-info-box">
            <text class="p-name">{{ p.name }}</text>
            <view class="p-meta">
              <view class="price-row">
                <text class="p-sym">¥</text>
                <text class="p-val">{{ p.price.toFixed(2) }}</text>
              </view>
              <text class="p-sales">已配 {{ p.sales }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- Empty -->
      <view class="empty-state-glass" v-if="!loading && !results.length">
        <text class="e-icon">🔭</text>
        <text class="e-text">未在此空域发现相关资源</text>
      </view>

      <view class="load-more-tip" v-if="results.length">
        <text>{{ noMore ? '— 已同步所有搜索结果 —' : '正在搜寻更多资源...' }}</text>
      </view>
      
      <view class="bottom-spacer"></view>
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
const statusBarHeight = ref(44)

const sortOptions = [
  { label: '综合', value: '' },
  { label: '销量', value: 'sales' },
  { label: '低价', value: 'price_asc' },
  { label: '高价', value: 'price_desc' },
]

onMounted(() => {
  uni.getSystemInfo({ success: (i) => { statusBarHeight.value = i.statusBarHeight || 44 } })
  history.value = JSON.parse(uni.getStorageSync('search_history') || '[]')
  loadHot()
})

async function loadHot() {
  try {
    const res: any = await request({ url: '/products/list?sort=sales&limit=8' })
    hotKeywords.value = (res?.data || []).map((p: any) => p.name).slice(0, 8)
  } catch {}
}

const quickSearch = (kw: string) => { keyword.value = kw; doSearch() }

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
    if (currentSort.value) {
      if (currentSort.value === 'price_asc') url += `&sort=price&order=asc`
      else if (currentSort.value === 'price_desc') url += `&sort=price&order=desc`
      else url += `&sort=${currentSort.value}`
    }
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
  if (h.length > 12) h = h.slice(0, 12)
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
.search-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
}

/* Header */
.search-header-glass {
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  position: sticky; top: 0; z-index: 100;
  padding: 30rpx 32rpx;
  display: flex; align-items: center; gap: 24rpx;
  border-bottom: 1px solid rgba(255,255,255,0.5);
}
.search-box-wrap {
  flex: 1; height: 80rpx;
  background: rgba(241,245,249,0.5);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  border-radius: 40rpx;
  display: flex; align-items: center; padding: 0 30rpx;
  border: 1px solid rgba(255,255,255,0.4);
}
.s-icon { font-size: 28rpx; margin-right: 16rpx; opacity: 0.5; }
.s-input { flex: 1; font-size: 26rpx; color: #1e293b; font-weight: 600; }
.p-class { color: #94a3b8; font-weight: 500; }
.s-clear { font-size: 24rpx; color: #cbd5e1; padding: 10rpx; }
.s-cancel { font-size: 28rpx; color: #3b82f6; font-weight: 700; }

/* Pre-Search */
.pre-search-sect { padding: 40rpx 32rpx; }
.section-box { margin-bottom: 60rpx; }
.sec-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30rpx; }
.sec-title { font-size: 30rpx; font-weight: 800; color: #334155; }
.sec-clear { font-size: 22rpx; color: #94a3b8; font-weight: 700; }
.sec-tip {
  font-size: 18rpx; color: #fff;
  background: linear-gradient(135deg, #f59e0b, #f97316);
  padding: 2rpx 10rpx; border-radius: 6rpx; font-weight: 900;
  box-shadow: 0 4rpx 10rpx rgba(245, 158, 11, 0.3);
}

.tag-cloud { display: flex; flex-wrap: wrap; gap: 20rpx; }
.glass-tag {
  padding: 12rpx 30rpx;
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border-radius: 30rpx;
  font-size: 24rpx; color: #64748b; font-weight: 600;
  border: 1px solid rgba(255,255,255,0.5);
  box-shadow: inset 0 1rpx 0 rgba(255,255,255,0.5);
  transition: all 0.2s;
}
.glass-tag:active { transform: scale(0.96); box-shadow: 0 0 16rpx rgba(120, 180, 255, 0.2); }
.glass-tag.hot {
  color: #f59e0b; border-color: rgba(251, 191, 36, 0.2);
  background: rgba(255,252,240,0.6);
}
.h-spark { margin-right: 6rpx; }

/* Sort Bar */
.sort-bar-glass {
  display: flex; padding: 20rpx 32rpx;
  background: rgba(255,255,255,0.45);
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(255,255,255,0.4);
}
.sort-item {
  margin-right: 48rpx; position: relative; padding: 10rpx 0;
}
.sort-item text { font-size: 24rpx; color: #64748b; font-weight: 700; }
.sort-item.active text { color: #3b82f6; }
.s-dot {
  position: absolute; bottom: -4rpx; left: 50%; transform: translateX(-50%);
  width: 6rpx; height: 6rpx; background: #3b82f6; border-radius: 50%;
  box-shadow: 0 0 8rpx rgba(59, 130, 246, 0.5);
}

/* Results */
.result-list { padding: 32rpx; display: flex; flex-wrap: wrap; gap: 24rpx; }
.result-card-glass {
  width: calc(50% - 12rpx);
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 32rpx;
  overflow: hidden;
  border: 1px solid rgba(255,255,255,0.5);
  box-shadow: 0 10rpx 30rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.6);
  transition: all 0.2s;
}
.result-card-glass:active { transform: scale(0.97); box-shadow: 0 0 20rpx rgba(120, 180, 255, 0.2); }
.p-img-box { position: relative; width: 100%; height: 320rpx; }
.p-img { width: 100%; height: 100%; }
.stock-tag {
  position: absolute; top: 16rpx; left: 16rpx;
  background: rgba(245, 158, 11, 0.85);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  color: #fff; font-size: 18rpx; padding: 4rpx 12rpx; border-radius: 10rpx; font-weight: 800;
}
.sold-overlay {
  position: absolute; inset: 0; background: rgba(0,0,0,0.25);
  display: flex; align-items: center; justify-content: center;
  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
}
.sold-overlay text { color: #fff; font-size: 24rpx; font-weight: 900; border: 2rpx solid #fff; padding: 8rpx 20rpx; border-radius: 10rpx; transform: rotate(-15deg); }

.p-info-box { padding: 20rpx; }
.p-name { font-size: 26rpx; font-weight: 700; color: #334155; display: block; height: 72rpx; line-height: 1.4; overflow: hidden; }
.p-meta { display: flex; justify-content: space-between; align-items: center; margin-top: 16rpx; }
.price-row { display: flex; align-items: baseline; }
.p-sym { font-size: 20rpx; color: #1e293b; font-weight: 800; }
.p-val { font-size: 32rpx; color: #1e293b; font-weight: 800; }
.p-sales { font-size: 20rpx; color: #94a3b8; font-weight: 600; }

.empty-state-glass { padding-top: 200rpx; display: flex; flex-direction: column; align-items: center; }
.e-icon { font-size: 100rpx; opacity: 0.1; }
.e-text { font-size: 24rpx; color: #94a3b8; margin-top: 20rpx; font-weight: 600; }

.load-more-tip { text-align: center; padding: 40rpx 0; }
.load-more-tip text { font-size: 22rpx; color: #cbd5e1; font-weight: 600; }

.bottom-spacer { height: 100rpx; }
.mt-xl { margin-top: 40rpx; }
</style>
