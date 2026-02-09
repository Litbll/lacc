<template>
  <view class="container">
    <!-- Coupon Stats -->
    <view class="stats-bar">
      <view class="stat-item">
        <text class="value">{{ myCoupons.length }}</text>
        <text class="label">我的优惠券</text>
      </view>
      <view class="divider"></view>
      <view class="stat-item">
        <text class="value">¥{{ totalSavings }}</text>
        <text class="label">累计节省</text>
      </view>
      <view class="divider"></view>
      <view class="stat-item" @click="viewMyCoupons">
        <text class="action">去查看</text>
        <text class="label">我的券包</text>
      </view>
    </view>

    <!-- Tabs -->
    <view class="tabs-wrapper">
      <view class="tabs">
        <view 
          v-for="tab in tabs" 
          :key="tab.value"
          class="tab-item"
          :class="{ active: currentTab === tab.value }"
          @click="switchTab(tab.value)"
        >
          {{ tab.label }}
        </view>
      </view>
    </view>

    <!-- Coupon List -->
    <scroll-view class="coupon-list" scroll-y @scrolltolower="loadMore">
      <view v-if="couponList.length > 0" class="list-content">
        <view 
          v-for="coupon in couponList" 
          :key="coupon.id"
          class="coupon-card"
          :class="{ claimed: coupon.claimed, expired: coupon.expired }"
        >
          <view class="coupon-left">
            <view class="amount">
              <text class="symbol">¥</text>
              <text class="value">{{ coupon.amount }}</text>
            </view>
            <text class="condition">满{{ coupon.minSpend }}可用</text>
          </view>
          <view class="coupon-divider">
            <view class="circle top"></view>
            <view class="line"></view>
            <view class="circle bottom"></view>
          </view>
          <view class="coupon-right">
            <view class="info">
              <text class="name">{{ coupon.name }}</text>
              <text class="desc">{{ coupon.desc }}</text>
              <text class="time">{{ coupon.time }}</text>
            </view>
            <view class="action">
              <button 
                v-if="!coupon.claimed && !coupon.expired" 
                class="btn-claim"
                @click="claimCoupon(coupon)"
              >
                立即领取
              </button>
              <button 
                v-else-if="coupon.claimed" 
                class="btn-claimed"
                disabled
              >
                已领取
              </button>
              <button 
                v-else 
                class="btn-expired"
                disabled
              >
                已过期
              </button>
            </view>
          </view>
        </view>

        <view v-if="loading" class="loading-more">加载中...</view>
        <view v-if="!hasMore && couponList.length > 0" class="no-more">没有更多了</view>
      </view>

      <!-- Empty State -->
      <view v-else class="empty-state">
        <text class="empty-icon">🎫</text>
        <text class="empty-text">暂无{{ currentTab === 'all' ? '' : tabs.find(t => t.value === currentTab)?.label }}优惠券</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';

const statusBarHeight = ref(0);
const currentTab = ref('all');
const loading = ref(false);
const hasMore = ref(true);

const tabs = [
  { label: '全部', value: 'all' },
  { label: '平台券', value: 'platform' },
  { label: '商家券', value: 'merchant' },
  { label: '运费券', value: 'shipping' },
];

const myCoupons = ref([
  { id: '1', name: '新用户专享券', amount: 20 },
  { id: '2', name: '冷链配送券', amount: 10 },
]);

const totalSavings = computed(() => {
  return myCoupons.value.reduce((sum, c) => sum + c.amount, 0);
});

const couponList = ref([
  {
    id: '1',
    name: '新用户专享券',
    amount: 20,
    minSpend: 100,
    desc: '全场通用，冷链商品除外',
    time: '有效期至 2024-03-01',
    type: 'platform',
    claimed: false,
    expired: false,
  },
  {
    id: '2',
    name: '冷链配送券',
    amount: 15,
    minSpend: 50,
    desc: '仅限冷链配送订单使用',
    time: '有效期至 2024-02-28',
    type: 'shipping',
    claimed: true,
    expired: false,
  },
  {
    id: '3',
    name: '满减优惠券',
    amount: 50,
    minSpend: 200,
    desc: '满200减50，限量领取',
    time: '有效期至 2024-02-25',
    type: 'platform',
    claimed: false,
    expired: false,
  },
  {
    id: '4',
    name: '商家联名券',
    amount: 30,
    minSpend: 150,
    desc: '指定商家商品可用',
    time: '已过期',
    type: 'merchant',
    claimed: false,
    expired: true,
  },
  {
    id: '5',
    name: '运费抵扣券',
    amount: 10,
    minSpend: 0,
    desc: '抵扣配送运费',
    time: '有效期至 2024-03-05',
    type: 'shipping',
    claimed: false,
    expired: false,
  },
]);

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
});

function switchTab(tab: string) {
  currentTab.value = tab;
  // 筛选逻辑
  if (tab === 'all') {
    // 显示全部
  } else {
    // 按类型筛选
  }
}

function claimCoupon(coupon: any) {
  uni.showLoading({ title: '领取中...' });
  setTimeout(() => {
    uni.hideLoading();
    coupon.claimed = true;
    myCoupons.value.push(coupon);
    uni.showToast({ title: '领取成功', icon: 'success' });
  }, 800);
}

function loadMore() {
  // 加载更多
}

function viewMyCoupons() {
  uni.showToast({ title: '查看我的优惠券', icon: 'none' });
}

function goBack() {
  uni.navigateBack();
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.stats-bar {
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 30rpx;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);

  .stat-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8rpx;

    .value {
      font-size: 40rpx;
      font-weight: 800;
      color: #fff;
    }

    .label {
      font-size: 24rpx;
      color: rgba(255, 255, 255, 0.8);
    }

    .action {
      font-size: 28rpx;
      font-weight: 600;
      color: #fcd34d;
    }
  }

  .divider {
    width: 1rpx;
    height: 60rpx;
    background: rgba(255, 255, 255, 0.2);
  }
}

.tabs-wrapper {
  background: #fff;
  padding: 0 20rpx;
  border-bottom: 1rpx solid #f1f5f9;

  .tabs {
    display: flex;

    .tab-item {
      padding: 24rpx 32rpx;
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
    }
  }
}

.coupon-list {
  height: calc(100vh - 360rpx - v-bind(statusBarHeight));
  padding: 20rpx;

  .list-content {
    .coupon-card {
      display: flex;
      background: #fff;
      border-radius: 20rpx;
      margin-bottom: 20rpx;
      overflow: hidden;
      box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.03);

      &.claimed {
        opacity: 0.7;
      }

      &.expired {
        opacity: 0.5;
      }

      .coupon-left {
        width: 200rpx;
        padding: 30rpx;
        background: linear-gradient(135deg, #f43f5e 0%, #e11d48 100%);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;

        .amount {
          display: flex;
          align-items: baseline;
          color: #fff;

          .symbol {
            font-size: 28rpx;
            font-weight: 600;
          }

          .value {
            font-size: 56rpx;
            font-weight: 800;
          }
        }

        .condition {
          font-size: 22rpx;
          color: rgba(255, 255, 255, 0.9);
          margin-top: 8rpx;
        }
      }

      .coupon-divider {
        width: 20rpx;
        position: relative;
        background: #fff;

        .circle {
          position: absolute;
          width: 20rpx;
          height: 20rpx;
          background: #f8fafc;
          border-radius: 50%;

          &.top {
            top: -10rpx;
          }

          &.bottom {
            bottom: -10rpx;
          }
        }

        .line {
          position: absolute;
          top: 10rpx;
          bottom: 10rpx;
          left: 50%;
          width: 2rpx;
          border-left: 2rpx dashed #e2e8f0;
          transform: translateX(-50%);
        }
      }

      .coupon-right {
        flex: 1;
        padding: 24rpx;
        display: flex;
        align-items: center;
        justify-content: space-between;

        .info {
          flex: 1;

          .name {
            display: block;
            font-size: 30rpx;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 8rpx;
          }

          .desc {
            display: block;
            font-size: 24rpx;
            color: #64748b;
            margin-bottom: 8rpx;
          }

          .time {
            display: block;
            font-size: 22rpx;
            color: #94a3b8;
          }
        }

        .action {
          margin-left: 20rpx;

          button {
            margin: 0;
            padding: 16rpx 24rpx;
            font-size: 24rpx;
            border-radius: 28rpx;
            line-height: 1.5;
            border: none;

            &::after {
              border: none;
            }
          }

          .btn-claim {
            background: linear-gradient(135deg, #f43f5e 0%, #e11d48 100%);
            color: #fff;
          }

          .btn-claimed {
            background: #e2e8f0;
            color: #94a3b8;
          }

          .btn-expired {
            background: #f1f5f9;
            color: #cbd5e1;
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
    }
  }
}
</style>
