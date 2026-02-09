<template>
  <view class="container">
    <!-- Status Tabs -->
    <view class="tabs-wrapper">
      <scroll-view class="tabs" scroll-x :scroll-into-view="`tab-${currentStatus}`" scroll-with-animation>
        <view 
          v-for="tab in statusTabs" 
          :key="tab.value"
          :id="`tab-${tab.value}`"
          class="tab-item"
          :class="{ active: currentStatus === tab.value }"
          @click="switchTab(tab.value)"
        >
          <text>{{ tab.label }}</text>
          <view v-if="tab.count > 0" class="badge">{{ tab.count }}</view>
        </view>
      </scroll-view>
    </view>

    <!-- Order List -->
    <scroll-view class="order-list" scroll-y @scrolltolower="loadMore" refresher-enabled :refresher-triggered="refreshing" @refresherrefresh="onRefresh">
      <view v-if="orderList.length > 0" class="list-content">
        <view v-for="order in orderList" :key="order.id" class="order-card" @click="goToDetail(order)">
          <view class="order-header">
            <text class="order-no">订单号: {{ order.order_no }}</text>
            <text class="order-status" :style="{ color: getStatusColor(order.status) }">{{ getStatusText(order.status) }}</text>
          </view>
          
          <view class="order-summary">
            <view class="summary-row">
              <text class="summary-label">配送方式</text>
              <text class="summary-value">{{ order.cold_chain_type === 'frozen' ? '冷冻' : '冷藏' }}</text>
            </view>
            <view class="summary-row">
              <text class="summary-label">订单金额</text>
              <text class="summary-amount">¥{{ order.total_price?.toFixed(2) || '0.00' }}</text>
            </view>
          </view>

          <view class="order-footer">
            <text class="order-time">{{ formatTime(order.created_at) }}</text>
            <view class="order-actions">
              <button 
                v-if="order.status === 'created'" 
                class="btn-primary"
                @click.stop="payOrder(order)"
              >立即支付</button>
              <button 
                v-if="['dispatched', 'in_transit'].includes(order.status)" 
                class="btn-primary"
                @click.stop="trackOrder(order)"
              >查看物流</button>
              <button 
                v-if="order.status === 'delivered'" 
                class="btn-primary"
                @click.stop="reviewOrder(order)"
              >去评价</button>
              <button 
                v-if="['created', 'pending', 'paid'].includes(order.status)" 
                class="btn-default"
                @click.stop="cancelOrder(order)"
              >取消订单</button>
              <button 
                v-if="order.status === 'delivered'" 
                class="btn-default"
                @click.stop="buyAgain(order)"
              >再次购买</button>
            </view>
          </view>
        </view>
        
        <view v-if="loading" class="loading-more">加载中...</view>
        <view v-if="!hasMore && orderList.length > 0" class="no-more">没有更多了</view>
      </view>
      
      <!-- Empty State -->
      <view v-else class="empty-state">
        <text class="empty-icon">📭</text>
        <text class="empty-text">暂无{{ currentStatus === 'all' ? '' : getStatusText(currentStatus) }}订单</text>
        <button class="btn-go-shop" @click="goToShop">去逛逛</button>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import { onLoad } from '@dcloudio/uni-app';
import { getOrderList, type Order } from '@/api/order';

const statusBarHeight = ref(0);
const currentStatus = ref('all');
const orderList = ref<Order[]>([]);
const loading = ref(false);
const refreshing = ref(false);
const hasMore = ref(true);
const page = ref(1);
const pageSize = 10;

const statusTabs = [
  { label: '全部', value: 'all', count: 0 },
  { label: '待支付', value: 'created', count: 0 },
  { label: '已支付', value: 'paid', count: 0 },
  { label: '配送中', value: 'in_transit', count: 0 },
  { label: '已送达', value: 'delivered', count: 0 },
  { label: '已取消', value: 'cancelled', count: 0 },
];

const statusMap: Record<string, { text: string; color: string }> = {
  created: { text: '待支付', color: '#f43f5e' },
  pending: { text: '待处理', color: '#f59e0b' },
  paid: { text: '已支付', color: '#10b981' },
  dispatched: { text: '已派单', color: '#3b82f6' },
  in_transit: { text: '配送中', color: '#6366f1' },
  delivered: { text: '已送达', color: '#10b981' },
  cancelled: { text: '已取消', color: '#94a3b8' },
};

onLoad((options: any) => {
  if (options.status) {
    currentStatus.value = options.status;
  }
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
  fetchOrders();
});

function getStatusText(status: string): string {
  return statusMap[status]?.text || status;
}

function getStatusColor(status: string): string {
  return statusMap[status]?.color || '#64748b';
}

function formatTime(timeStr: string): string {
  if (!timeStr) return '';
  const date = new Date(timeStr);
  return `${date.getMonth() + 1}月${date.getDate()}日 ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
}

async function fetchOrders(isRefresh = false) {
  if (loading.value) return;
  loading.value = true;
  
  try {
    if (isRefresh) {
      page.value = 1;
      orderList.value = [];
    }
    
    if (currentStatus.value !== 'all') {
      // handled below
    }
    
    const limit = pageSize;
    const offset = (page.value - 1) * pageSize;
    const res = await getOrderList({
      status: currentStatus.value === 'all' ? undefined : currentStatus.value,
      limit,
      offset,
    });
    
    if (isRefresh) {
      orderList.value = res;
    } else {
      orderList.value.push(...res);
    }
    
    hasMore.value = res.length === pageSize;
  } catch (e) {
    console.error('获取订单失败:', e);
    uni.showToast({ title: '获取订单失败', icon: 'none' });
  } finally {
    loading.value = false;
    refreshing.value = false;
  }
}

function switchTab(status: string) {
  currentStatus.value = status;
  fetchOrders(true);
}

function onRefresh() {
  refreshing.value = true;
  fetchOrders(true);
}

function loadMore() {
  if (!hasMore.value || loading.value) return;
  page.value++;
  fetchOrders();
}

function goBack() {
  uni.navigateBack();
}

function goToDetail(order: Order) {
  uni.navigateTo({ url: `/pages/order/detail?id=${order.id}` });
}

function goToShop() {
  uni.switchTab({ url: '/pages/index/index' });
}

function payOrder(order: Order) {
  uni.showToast({ title: '跳转支付...', icon: 'loading' });
  setTimeout(() => {
    uni.showToast({ title: '支付成功', icon: 'success' });
  }, 1500);
}

function trackOrder(order: Order) {
  uni.navigateTo({ url: `/pages/order/tracking?orderId=${order.id}` });
}

function reviewOrder(order: Order) {
  uni.navigateTo({ url: `/pages/order/review?id=${order.id}` });
}

function cancelOrder(order: Order) {
  uni.showModal({
    title: '确认取消',
    content: '确定要取消该订单吗？',
    confirmColor: '#f43f5e',
    success: (res) => {
      if (res.confirm) {
        uni.showToast({ title: '已取消', icon: 'success' });
        fetchOrders(true);
      }
    }
  });
}

function buyAgain(order: Order) {
  uni.switchTab({ url: '/pages/index/index' });
}

watch(currentStatus, () => {
  page.value = 1;
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.tabs-wrapper {
  background: #fff;
  padding: 0 20rpx;
  border-bottom: 1rpx solid #f1f5f9;

  .tabs {
    white-space: nowrap;

    .tab-item {
      display: inline-flex;
      align-items: center;
      padding: 24rpx 24rpx;
      font-size: 28rpx;
      color: #64748b;
      position: relative;

      &.active {
        color: #6366f1;
        font-weight: 700;

        &::after {
          content: '';
          position: absolute;
          bottom: 0;
          left: 50%;
          transform: translateX(-50%);
          width: 40rpx;
          height: 4rpx;
          background: #6366f1;
          border-radius: 2rpx;
        }
      }

      .badge {
        margin-left: 8rpx;
        min-width: 32rpx;
        height: 32rpx;
        padding: 0 10rpx;
        background: #f43f5e;
        color: #fff;
        font-size: 20rpx;
        border-radius: 16rpx;
        display: flex;
        align-items: center;
        justify-content: center;
      }
    }
  }
}

.order-list {
  height: calc(100vh - 200rpx - v-bind(statusBarHeight));

  .list-content {
    padding: 20rpx;
  }

  .order-card {
    background: #fff;
    border-radius: 24rpx;
    padding: 24rpx;
    margin-bottom: 20rpx;
    box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.03);

    .order-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20rpx;

      .order-no {
        font-size: 24rpx;
        color: #94a3b8;
      }

      .order-status {
        font-size: 26rpx;
        font-weight: 700;
      }
    }

    .order-goods {
      display: flex;
      align-items: center;
      padding: 20rpx 0;
      border-top: 1rpx solid #f8fafc;
      border-bottom: 1rpx solid #f8fafc;

      .goods-image {
        width: 120rpx;
        height: 120rpx;
        border-radius: 16rpx;
        overflow: hidden;
        background: #f1f5f9;

        image {
          width: 100%;
          height: 100%;
        }

        .placeholder-img {
          width: 100%;
          height: 100%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 48rpx;
        }
      }

      .goods-info {
        flex: 1;
        margin: 0 20rpx;

        .goods-name {
          display: block;
          font-size: 28rpx;
          font-weight: 600;
          color: #1e293b;
          margin-bottom: 8rpx;
        }

        .goods-desc {
          display: block;
          font-size: 24rpx;
          color: #94a3b8;
        }
      }

      .goods-price {
        text-align: right;

        .price {
          display: block;
          font-size: 30rpx;
          font-weight: 700;
          color: #1e293b;
        }

        .count {
          display: block;
          font-size: 24rpx;
          color: #94a3b8;
          margin-top: 4rpx;
        }
      }
    }

    .order-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 20rpx;

      .order-time {
        font-size: 24rpx;
        color: #94a3b8;
      }

      .order-actions {
        display: flex;
        gap: 16rpx;

        button {
          margin: 0;
          padding: 12rpx 24rpx;
          font-size: 24rpx;
          border-radius: 28rpx;
          line-height: 1.5;

          &::after {
            border: none;
          }
        }

        .btn-primary {
          background: #6366f1;
          color: #fff;
        }

        .btn-default {
          background: #f1f5f9;
          color: #64748b;
        }
      }
    }
  }

  .loading-more, .no-more {
    text-align: center;
    padding: 30rpx;
    font-size: 24rpx;
    color: #94a3b8;
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 200rpx 40rpx;

    .empty-icon {
      font-size: 120rpx;
      margin-bottom: 30rpx;
    }

    .empty-text {
      font-size: 28rpx;
      color: #94a3b8;
      margin-bottom: 40rpx;
    }

    .btn-go-shop {
      padding: 20rpx 60rpx;
      background: #6366f1;
      color: #fff;
      font-size: 28rpx;
      border-radius: 40rpx;
      border: none;

      &::after {
        border: none;
      }
    }
  }
}
</style>
