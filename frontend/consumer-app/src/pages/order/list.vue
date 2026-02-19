<template>
  <view class="order-list-page">
    <!-- Status Tabs -->
    <view class="status-tabs">
      <text
        v-for="tab in tabs"
        :key="tab.value"
        class="status-tab"
        :class="{ active: currentStatus === tab.value }"
        @tap="switchTab(tab.value)"
      >{{ tab.label }}</text>
    </view>

    <!-- Order List -->
    <scroll-view scroll-y class="order-scroll" @scrolltolower="loadMore" refresher-enabled :refresher-triggered="refreshing" @refresherrefresh="onRefresh">
      <view v-for="order in orders" :key="order.id" class="card order-card" @tap="goDetail(order.id)">
        <!-- Header -->
        <view class="flex-between mb-sm">
          <text class="text-sm text-secondary">{{ order.order_no }}</text>
          <text class="order-status" :class="'status-' + order.status">{{ statusText(order.status) }}</text>
        </view>

        <!-- Items -->
        <view v-for="item in (order.items || []).slice(0, 2)" :key="item.id" class="order-item-row">
          <image :src="item.image_url || '/static/placeholder.png'" class="order-item-img" mode="aspectFill" />
          <view class="order-item-info">
            <text class="text-ellipsis">{{ item.name }}</text>
            <view class="flex-between mt-sm">
              <text class="price-sm">{{ (item.unit_price || item.total_price / item.quantity).toFixed(2) }}</text>
              <text class="text-sm text-secondary">×{{ item.quantity }}</text>
            </view>
          </view>
        </view>
        <text class="text-sm text-secondary" v-if="(order.items || []).length > 2">
          共{{ order.items.length }}种商品
        </text>

        <!-- Footer -->
        <view class="divider" style="margin:12rpx 0;"></view>
        <view class="flex-between items-center">
          <text class="text-sm text-secondary">{{ formatDate(order.created_at) }}</text>
          <view class="flex items-center">
            <text class="text-md mr-sm">合计：</text>
            <text class="price-sm">{{ order.total_price.toFixed(2) }}</text>
          </view>
        </view>

        <!-- Actions -->
        <view class="order-actions" v-if="order.status === 'created' || order.status === 'dispatched' || order.status === 'delivered'">
          <button v-if="order.status === 'created'" class="btn btn-primary btn-sm" @tap.stop="goPay(order.id)">去支付</button>
          <button v-if="order.status === 'dispatched'" class="btn btn-outline btn-sm" @tap.stop="goTracking(order.id)">查看物流</button>
          <button v-if="order.status === 'delivered'" class="btn btn-accent btn-sm" @tap.stop="confirmReceipt(order.id)">确认收货</button>
        </view>
      </view>

      <view class="empty-state" v-if="!loading && !orders.length">
        <text style="font-size:64rpx;">📦</text>
        <text class="empty-text">暂无订单</text>
        <button class="btn btn-primary btn-sm" @tap="goShopping">去逛逛</button>
      </view>

      <view class="load-status" v-if="orders.length">
        <text class="text-sm text-secondary">{{ noMore ? '— 没有更多了 —' : '加载中...' }}</text>
      </view>
      <view style="height:20rpx;"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const orders = ref<any[]>([])
const currentStatus = ref('')
const loading = ref(false)
const refreshing = ref(false)
const noMore = ref(false)
const offset = ref(0)
const limit = 10

const tabs = [
  { label: '全部', value: '' },
  { label: '待付款', value: 'created' },
  { label: '配送中', value: 'dispatched' },
  { label: '已完成', value: 'confirmed' },
  { label: '已取消', value: 'cancelled' },
]

const statusMap: Record<string, string> = {
  created: '待付款', paid: '已支付', dispatched: '配送中',
  delivered: '已送达', confirmed: '已完成', cancelled: '已取消',
}

function statusText(s: string) { return statusMap[s] || s }

onLoad((query: any) => {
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
    let url = `/orders/mine?limit=${limit}&offset=${offset.value}`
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

async function confirmReceipt(id: number) {
  uni.showModal({
    title: '确认收货',
    content: '确认已收到商品？',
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
.order-list-page { min-height: 100vh; background: var(--color-bg); }

.status-tabs {
  display: flex; background: var(--color-card);
  padding: 0 8rpx; position: sticky; top: 0; z-index: 50;
  box-shadow: var(--shadow-sm);
}
.status-tab {
  flex: 1; text-align: center; padding: 24rpx 0;
  font-size: 26rpx; color: var(--color-text-secondary);
  border-bottom: 4rpx solid transparent;
}
.status-tab.active {
  color: var(--color-primary); font-weight: 600;
  border-bottom-color: var(--color-primary);
}

.order-scroll { height: calc(100vh - 80rpx); padding: 16rpx; }

.order-card { margin-bottom: 16rpx; }
.order-status { font-size: 24rpx; font-weight: 600; }
.status-created { color: var(--color-warning); }
.status-paid { color: var(--color-primary); }
.status-dispatched { color: #1890FF; }
.status-delivered { color: var(--color-success); }
.status-confirmed { color: var(--color-text-secondary); }
.status-cancelled { color: var(--color-danger); }

.order-item-row { display: flex; padding: 8rpx 0; }
.order-item-img { width: 100rpx; height: 100rpx; border-radius: 8rpx; margin-right: 16rpx; flex-shrink: 0; }
.order-item-info { flex: 1; }

.order-actions { display: flex; justify-content: flex-end; gap: 12rpx; margin-top: 12rpx; }

.load-status { text-align: center; padding: 24rpx; }
</style>
