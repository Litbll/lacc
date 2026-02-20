<template>
  <view class="search-page">
    <!-- Animated Mesh Background Cluster -->
    <view class="lg-mesh-bg">
      <view class="lg-blob"></view>
      <view class="lg-blob lg-blob-2"></view>
      <view class="lg-blob lg-blob-3"></view>
    </view>

    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Immersive Search Header -->
    <view class="search-header-glass lg-glimmer">
      <view class="search-box-wrap" :class="{ focus: isFocused }">
        <text class="s-icon">🔍</text>
        <input
          v-model="keyword"
          class="s-input"
          placeholder="探索低空冷链鲜物..."
          placeholder-class="p-class"
          focus
          confirm-type="search"
          @focus="isFocused = true"
          @blur="isFocused = false"
          @confirm="doSearch"
        />
        <view v-if="keyword" class="s-clear" @tap="keyword = ''">✕</view>
      </view>
      <text class="s-cancel" @tap="goBack">取消</text>
    </view>

    <!-- Content Area -->
    <view class="search-body">
      <!-- History & Discovery (Before Search) -->
      <view v-if="!searched" class="pre-search-sect">
        <view class="section-box" v-if="history.length">
          <view class="sec-head">
            <text class="sec-title">搜索历史</text>
            <view class="sec-clear-btn" @tap="clearHistory">
              <text class="clear-icon">🗑️</text>
              <text>清空</text>
            </view>
          </view>
          <view class="tag-cloud">
            <view 
              v-for="(h, i) in history" 
              :key="i" 
              class="glass-tag-pill lg-float-tag" 
              :style="{ animationDelay: (i * 0.15) + 's' }" 
              @tap="quickSearch(h)"
            >
              {{ h }}
            </view>
          </view>
        </view>

        <view class="section-box mt-xl">
          <view class="sec-head">
            <text class="sec-title">空中发现</text>
            <text class="sec-badge">DISCOVER</text>
          </view>
          <view class="tag-cloud">
            <view 
              v-for="(h, i) in hotKeywords" 
              :key="i" 
              class="glass-tag-pill hot lg-float-tag" 
              :style="{ animationDelay: (i * 0.2) + 's' }" 
              @tap="quickSearch(h)"
            >
              <text class="h-spark" v-if="i < 3">🔥</text>
              <text>{{ h }}</text>
            </view>
          </view>
        </view>
      </view>

      <!-- Search Results -->
      <scroll-view v-else scroll-y class="result-scroll" @scrolltolower="loadMore" show-scrollbar="false">
        <view class="filter-pill-bar">
          <view
            v-for="s in sortOptions"
            :key="s.value"
            class="filter-pill"
            :class="{ active: currentSort === s.value }"
            @tap="changeSort(s.value)"
          >
            <text>{{ s.label }}</text>
          </view>
        </view>

        <view class="gallery-layout" v-if="results.length">
          <view
            v-for="p in results"
            :key="p.id"
            class="product-acrylic-card"
            @tap="goProduct(p.id)"
          >
            <view class="acrylic-img-wrap">
              <image :src="p.image_url || '/static/placeholder.png'" mode="aspectFill" class="p-img" />
              <view class="acrylic-glass-overlay"></view>
              <view class="chain-badge" v-if="p.cold_chain_type === 'cold'">❄️ 冷链</view>
              <view class="sold-out-blur" v-if="p.stock <= 0">
                <text>已预订罄</text>
              </view>
            </view>
            <view class="acrylic-content">
              <text class="p-title">{{ p.name }}</text>
              <view class="p-footer">
                <view class="price-wrap">
                  <text class="sym">¥</text>
                  <text class="val">{{ p.price.toFixed(2) }}</text>
                </view>
                <text class="sales">已搜寻 {{ p.sales }}</text>
              </view>
            </view>
          </view>
        </view>

        <!-- Empty / No Results -->
        <view class="empty-acrylic-sect" v-if="!loading && !results.length">
          <view class="empty-glass-circle">
            <text class="e-emoji">🛰️</text>
          </view>
          <text class="e-main">空域无此资源</text>
          <text class="e-sub">换个关键词试试，或许它就在云层之后</text>
        </view>

        <view class="load-more-acrylic" v-if="results.length">
          <text>{{ noMore ? '— 搜索已封顶 —' : '正在解析深层数据...' }}</text>
        </view>
        
        <view class="safe-area-bottom"></view>
      </scroll-view>
    </view>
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
const isFocused = ref(false)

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
  position: relative;
  overflow: hidden;
}

/* Header */
.search-header-glass {
  position: sticky; top: 0; z-index: 100;
  padding: 30rpx 32rpx;
  display: flex; align-items: center; gap: 24rpx;
  background: rgba(255,255,255,0.3);
  backdrop-filter: blur(40px); -webkit-backdrop-filter: blur(40px);
  border-bottom: 1px solid rgba(255,255,255,0.4);
}
.search-box-wrap {
  flex: 1; height: 84rpx;
  background: rgba(255,255,255,0.4);
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  border-radius: 42rpx;
  display: flex; align-items: center; padding: 0 32rpx;
  border: 1px solid rgba(255,255,255,0.5);
  transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.search-box-wrap.focus {
  background: rgba(255,255,255,0.8);
  box-shadow: 0 0 30rpx rgba(59, 130, 246, 0.2);
  transform: scale(1.02);
}
.s-icon { font-size: 32rpx; opacity: 0.4; margin-right: 20rpx; }
.s-input { flex: 1; font-size: 28rpx; color: #1e293b; font-weight: 700; }
.p-class { color: #94a3b8; font-weight: 500; }
.s-clear { font-size: 24rpx; color: #cbd5e1; padding: 10rpx; }
.s-cancel { font-size: 28rpx; color: #3b82f6; font-weight: 800; }

.search-body { position: relative; z-index: 5; }

/* Pre-Search Sections */
.pre-search-sect { padding: 40rpx 32rpx; }
.section-box { margin-bottom: 60rpx; }
.sec-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30rpx; }
.sec-title { font-size: 32rpx; font-weight: 800; color: #1e293b; letter-spacing: 1rpx; }
.sec-clear-btn { display: flex; align-items: center; gap: 8rpx; padding: 8rpx 20rpx; background: rgba(0,0,0,0.04); border-radius: 20rpx; }
.sec-clear-btn text { font-size: 20rpx; color: #94a3b8; font-weight: 700; }
.sec-badge { font-size: 18rpx; color: #3b82f6; background: rgba(59,130,246,0.1); padding: 4rpx 12rpx; border-radius: 8rpx; font-weight: 900; }

.tag-cloud { display: flex; flex-wrap: wrap; gap: 16rpx; }
.glass-tag-pill {
  padding: 14rpx 32rpx;
  background: rgba(255,255,255,0.4);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border-radius: 40rpx;
  font-size: 24rpx; color: #475569; font-weight: 700;
  border: 1px solid rgba(255,255,255,0.6);
  box-shadow: 0 4rpx 15rpx rgba(0,0,0,0.03);
}
.glass-tag-pill.hot {
  background: linear-gradient(135deg, rgba(255,253,240,0.6) 0%, rgba(255,255,255,0.4) 100%);
  color: #d97706; border-color: rgba(245,158,11,0.2);
}
.h-spark { font-size: 24rpx; margin-right: 8rpx; }

/* Filter Pill Bar */
.filter-pill-bar {
  display: flex; gap: 24rpx; padding: 24rpx 32rpx;
  background: rgba(255,255,255,0.2);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
}
.filter-pill {
  padding: 10rpx 28rpx; border-radius: 30rpx;
  background: rgba(255,255,255,0.4);
  border: 1px solid rgba(255,255,255,0.6);
  transition: all 0.2s;
}
.filter-pill text { font-size: 22rpx; color: #64748b; font-weight: 700; }
.filter-pill.active {
  background: #3b82f6; border-color: #3b82f6;
  box-shadow: 0 8rpx 20rpx rgba(59,130,246,0.2);
}
.filter-pill.active text { color: #fff; }

/* Product Acrylic Cards */
.gallery-layout { padding: 32rpx; display: flex; flex-wrap: wrap; gap: 24rpx; }
.product-acrylic-card {
  width: calc(50% - 12rpx);
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(30px); -webkit-backdrop-filter: blur(30px);
  border-radius: 40rpx; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.7);
  box-shadow: 0 16rpx 40rpx rgba(0,0,0,0.05);
  transition: all 0.3s cubic-bezier(0.19, 1, 0.22, 1);
}
.product-acrylic-card:active { transform: translateY(4rpx) scale(0.98); }
.acrylic-img-wrap { position: relative; width: 100%; height: 320rpx; }
.acrylic-glass-overlay { position: absolute; inset: 0; background: linear-gradient(to bottom, transparent 60%, rgba(255,255,255,0.4)); }
.p-img { width: 100%; height: 100%; }
.chain-badge {
  position: absolute; top: 20rpx; right: 20rpx;
  background: rgba(59,130,246,0.8); backdrop-filter: blur(6px);
  color: #fff; font-size: 18rpx; padding: 6rpx 14rpx; border-radius: 12rpx; font-weight: 900;
}
.sold-out-blur {
  position: absolute; inset: 0; background: rgba(0,0,0,0.15);
  backdrop-filter: grayscale(1) blur(4px);
  display: flex; align-items: center; justify-content: center;
}
.sold-out-blur text {
  color: #fff; font-size: 22rpx; font-weight: 800; border: 3rpx solid #fff;
  padding: 10rpx 24rpx; border-radius: 4rpx; text-transform: uppercase;
}

.acrylic-content { padding: 24rpx; }
.p-title { font-size: 26rpx; font-weight: 800; color: #1e293b; display: block; line-height: 1.4; height: 72rpx; overflow: hidden; }
.p-footer { display: flex; justify-content: space-between; align-items: flex-end; margin-top: 20rpx; }
.price-wrap { display: flex; align-items: baseline; color: #1e293b; }
.price-wrap .sym { font-size: 20rpx; font-weight: 900; }
.price-wrap .val { font-size: 34rpx; font-weight: 900; }
.sales { font-size: 20rpx; color: #94a3b8; font-weight: 700; margin-bottom: 4rpx; }

/* Empty Acrylic State */
.empty-acrylic-sect { padding-top: 180rpx; text-align: center; }
.empty-glass-circle {
  width: 160rpx; height: 160rpx; margin: 0 auto 40rpx;
  background: rgba(255,255,255,0.4); border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  border: 1px solid rgba(255,255,255,0.6);
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.05);
}
.e-emoji { font-size: 80rpx; animation: bounce 4s infinite ease-in-out; }
@keyframes bounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-20rpx); } }
.e-main { font-size: 30rpx; font-weight: 900; color: #334155; display: block; }
.e-sub { font-size: 22rpx; color: #94a3b8; font-weight: 600; margin-top: 16rpx; display: block; }

.load-more-acrylic { text-align: center; padding: 60rpx 0; }
.load-more-acrylic text { font-size: 22rpx; color: #94a3b8; font-weight: 700; letter-spacing: 2rpx; opacity: 0.6; }

.safe-area-bottom { height: 120rpx; }
.mt-xl { margin-top: 40rpx; }
</style>
