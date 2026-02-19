<template>
  <view class="order-list-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>
    
    <!-- Immersive Header & Tabs -->
    <view class="header-glass">
      <view class="page-title-row">
        <text class="title">我的订单</text>
        <view class="history-badge">航路存留已同步</view>
      </view>
      
      <scroll-view scroll-x class="tabs-scroll" show-scrollbar="false">
        <view class="tabs-list">
          <view
            v-for="tab in tabs"
            :key="tab.value"
            class="tab-item"
            :class="{ active: currentStatus === tab.value }"
            @tap="switchTab(tab.value)"
          >
            <text class="t-lab">{{ tab.label }}</text>
            <view class="t-line" v-if="currentStatus === tab.value"></view>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- Scrollable Content -->
    <scroll-view 
      scroll-y 
      class="order-scroll" 
      @scrolltolower="loadMore" 
      refresher-enabled 
      :refresher-triggered="refreshing" 
      @refresherrefresh="onRefresh"
      show-scrollbar="false"
    >
      <view class="list-container">
        <!-- Empty State -->
        <view class="empty-glass" v-if="!loading && !orders.length">
          <view class="e-icon">🥡</view>
          <text class="e-text">还没有相关的配送记录</text>
          <view class="e-btn" @tap="goShopping">去选购新鲜食材</view>
        </view>

        <!-- Order Cards -->
        <view 
          v-for="order in orders" 
          :key="order.id" 
          class="glass-card order-card" 
          @tap="goDetail(order.id)"
        >
          <view class="card-head">
            <text class="order-no">#{{ order.order_no.slice(-8) }}</text>
            <view class="status-badge" :class="'s-' + order.status">
              <text>{{ statusText(order.status) }}</text>
            </view>
          </view>

          <view class="card-body">
            <view v-for="item in (order.items || []).slice(0, 3)" :key="item.id" class="p-row">
              <image :src="item.image_url || '/static/placeholder.png'" class="p-img" mode="aspectFill" />
              <view class="p-info">
                <text class="p-name">{{ item.name }}</text>
                <text class="p-sub">共 {{ item.quantity }} 件</text>
              </view>
            </view>
            <view class="more-hint" v-if="(order.items || []).length > 3">
              <text>及其他 {{ order.items.length - 3 }} 件商品...</text>
            </view>
          </view>

          <view class="card-foot">
            <text class="order-time">{{ formatDate(order.created_at) }}</text>
            <view class="total-info">
              <text class="lab">总计</text>
              <text class="val">¥{{ order.total_price.toFixed(2) }}</text>
            </view>
          </view>

          <!-- Quick Actions -->
          <view class="card-actions" v-if="hasActions(order)">
            <view v-if="order.status === 'created'" class="act-btn primary" @tap.stop="goPay(order.id)">
              <text>立即支付</text>
            </view>
            <view v-if="order.status === 'dispatched'" class="act-btn outline" @tap.stop="goTracking(order.id)">
              <text>实时追踪</text>
            </view>
            <view v-if="order.status === 'delivered'" class="act-btn secondary" @tap.stop="confirmReceipt(order.id)">
              <text>确认签收</text>
            </view>
          </view>
        </view>

        <view class="load-more-sect" v-if="orders.length">
          <text>{{ noMore ? '— 所有的新鲜都在这里了 —' : '正在对接云端数据...' }}</text>
        </view>
        
        <view class="bottom-spacer"></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const orders = ref<any[]>([])
const currentStatus = ref('')
const loading = ref(false)
const refreshing = ref(false)
const noMore = ref(false)
const offset = ref(0)
const limit = 10
const statusBarHeight = ref(44)

const tabs = [
  { label: '全部', value: '' },
  { label: '待付款', value: 'created' },
  { label: '配送中', value: 'dispatched' },
  { label: '已完成', value: 'confirmed' },
  { label: '已取消', value: 'cancelled' },
]

const statusMap: Record<string, string> = {
  created: '待付款', paid: '等候出库', dispatched: '无人机配送',
  delivered: '已送达', confirmed: '已完成', cancelled: '已关闭',
}

function statusText(s: string) { return statusMap[s] || s }

onLoad((query: any) => {
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
  if (query?.status) currentStatus.value = query.status
})

onShow(() => { refresh() })

function switchTab(s: string) {
  currentStatus.value = s
  refresh()
}

function refresh() {
  offset.value = 0; noMore.value = false; orders.value = []; loadOrders()
}

function onRefresh() { refreshing.value = true; refresh() }

async function loadOrders() {
  loading.value = true
  try {
    let url = `/orders/me?limit=${limit}&offset=${offset.value}`
    if (currentStatus.value) url += `&status=${currentStatus.value}`
    const res: any = await request({ url })
    const data = res?.data || []
    if (offset.value === 0) orders.value = data
    else orders.value.push(...data)
    offset.value += data.length
    noMore.value = data.length < limit
  } catch {} finally {
    loading.value = false
    refreshing.value = false
  }
}

function loadMore() { if (!noMore.value && !loading.value) loadOrders() }

function hasActions(order: any) {
  return ['created', 'dispatched', 'delivered'].includes(order.status)
}

async function confirmReceipt(id: number) {
  uni.showModal({
    title: '签收回执',
    content: '确认货物已从无人机降落仓安全取出？',
    confirmColor: '#3b82f6',
    success: async (r) => {
      if (r.confirm) {
        await request({ url: `/orders/${id}/confirm`, method: 'POST' })
        uni.showToast({ title: '已确认收货', icon: 'success' })
        refresh()
      }
    },
  })
}

function formatDate(d: string) { return d ? d.substring(0, 16).replace('T', ' ') : '' }
function goDetail(id: number) { uni.navigateTo({ url: `/pages/order/detail?id=${id}` }) }
function goPay(id: number) { uni.navigateTo({ url: `/pages/order/detail?id=${id}&pay=1` }) }
function goTracking(id: number) { uni.navigateTo({ url: `/pages/order/tracking?id=${id}` }) }
function goShopping() { uni.switchTab({ url: '/pages/index/index' }) }
</script>

<style scoped>
.order-list-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
}

/* Header (Glass) */
.header-glass {
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  position: sticky; top: 0; z-index: 100;
  padding-bottom: 30rpx;
  border-bottom: 1px solid rgba(255,255,255,0.5);
}
.page-title-row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 40rpx 32rpx 20rpx;
}
.page-title-row .title { font-size: 36rpx; font-weight: 800; color: #1e293b; }
.history-badge { font-size: 18rpx; color: #94a3b8; font-weight: 700; background: #f8fafc; padding: 4rpx 12rpx; border-radius: 20rpx; }

.tabs-scroll { white-space: nowrap; width: 100%; border-top: none; }
.tabs-list { padding: 0 32rpx; display: flex; gap: 40rpx; }
.tab-item { position: relative; padding: 20rpx 0; }
.tab-item .t-lab { font-size: 26rpx; color: #64748b; font-weight: 600; transition: all 0.2s; }
.tab-item.active .t-lab { color: #3b82f6; font-weight: 800; }
.tab-item .t-line {
  position: absolute; bottom: 0; left: 0; right: 0;
  height: 6rpx; background: #3b82f6; border-radius: 3rpx;
  box-shadow: 0 4rpx 10rpx rgba(59, 130, 246, 0.3);
}

.order-scroll { height: calc(100vh - 120rpx); }
.list-container { padding: 24rpx 32rpx; }

/* Empty */
.empty-glass {
  padding-top: 200rpx; display: flex; flex-direction: column; align-items: center;
}
.e-icon { font-size: 100rpx; opacity: 0.1; }
.e-text { font-size: 24rpx; color: #94a3b8; margin-top: 20rpx; font-weight: 600; }
.e-btn {
  margin-top: 40rpx; padding: 16rpx 40rpx;
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border-radius: 40rpx; color: #3b82f6; font-size: 24rpx; font-weight: 800;
  box-shadow: 0 10rpx 30rpx rgba(100,120,160,0.06);
  border: 1px solid rgba(255,255,255,0.5);
  transition: all 0.2s;
}
.e-btn:active {
  box-shadow: 0 0 24rpx rgba(59, 130, 246, 0.3);
}

/* Order Card */
.glass-card {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  transition: all 0.2s;
  position: relative; overflow: hidden;
}
.glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}
.glass-card:active { transform: scale(0.98); box-shadow: 0 0 24rpx rgba(120, 180, 255, 0.2); }

.card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24rpx; }
.order-no { font-size: 22rpx; color: #cbd5e1; font-family: monospace; font-weight: 600; }

.status-badge { padding: 4rpx 16rpx; border-radius: 12rpx; }
.status-badge text { font-size: 20rpx; font-weight: 800; }
.s-created { background: rgba(255,248,225,0.6); backdrop-filter: blur(6px); } .s-created text { color: #f59e0b; }
.s-dispatched { background: rgba(239,246,255,0.6); backdrop-filter: blur(6px); } .s-dispatched text { color: #3b82f6; }
.s-delivered { background: rgba(240,253,244,0.6); backdrop-filter: blur(6px); } .s-delivered text { color: #10b981; }
.s-confirmed { background: rgba(241,245,249,0.6); backdrop-filter: blur(6px); } .s-confirmed text { color: #64748b; }
.s-cancelled { background: rgba(254,242,242,0.6); backdrop-filter: blur(6px); } .s-cancelled text { color: #ef4444; }

.card-body { margin-bottom: 30rpx; }
.p-row { display: flex; align-items: center; gap: 20rpx; margin-bottom: 12rpx; }
.p-img { width: 80rpx; height: 80rpx; border-radius: 16rpx; background: #f8fafc; flex-shrink: 0; }
.p-info { flex: 1; }
.p-name { font-size: 26rpx; color: #334155; font-weight: 700; display: block; }
.p-sub { font-size: 20rpx; color: #94a3b8; margin-top: 4rpx; display: block; font-weight: 500; }
.more-hint { font-size: 20rpx; color: #cbd5e1; margin-top: 10rpx; padding-left: 100rpx; }

.card-foot {
  display: flex; justify-content: space-between; align-items: center;
  padding-top: 24rpx; border-top: 1px solid rgba(0,0,0,0.02);
}
.order-time { font-size: 22rpx; color: #cbd5e1; font-weight: 600; }
.total-info { display: flex; align-items: baseline; gap: 12rpx; }
.total-info .lab { font-size: 20rpx; color: #94a3b8; font-weight: 700; }
.total-info .val { font-size: 32rpx; color: #1e293b; font-weight: 800; }

.card-actions { display: flex; justify-content: flex-end; gap: 16rpx; margin-top: 32rpx; }
.act-btn { padding: 12rpx 32rpx; border-radius: 30rpx; font-size: 22rpx; font-weight: 800; }
.act-btn.primary {
  background: linear-gradient(135deg, #3b82f6, #6366f1); color: #fff;
  box-shadow: 0 4rpx 15rpx rgba(59, 130, 246, 0.3);
  transition: all 0.2s; position: relative; overflow: hidden;
}
.act-btn.primary:active { box-shadow: 0 0 24rpx rgba(120, 180, 255, 0.5); }
.act-btn.outline { border: 1px solid rgba(59,130,246,0.5); color: #3b82f6; backdrop-filter: blur(8px); }
.act-btn.secondary { background: #f1f5f9; color: #64748b; }

.load-more-sect { text-align: center; padding: 40rpx 0; }
.load-more-sect text { font-size: 22rpx; color: #cbd5e1; font-weight: 600; }

.bottom-spacer { height: 100rpx; }
</style>
