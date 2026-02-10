<template>
  <view class="container">
    <!-- Coupon Stats -->
    <view class="stats-bar">
    <view class="stat-item">
      <text class="value">{{ usableCoupons.length }}</text>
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
      <view v-if="filteredCoupons.length > 0" class="list-content">
        <view
          v-for="coupon in filteredCoupons"
          :key="coupon.id"
          class="coupon-card"
          :class="{ claimed: coupon.claimed, expired: coupon.expired }"
        >
          <view class="coupon-left">
            <view class="amount">
              <text v-if="coupon.valueUnit" class="symbol">{{ coupon.valueUnit }}</text>
              <text class="value">{{ coupon.valueText }}</text>
            </view>
            <text class="condition">{{ coupon.condition }}</text>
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
              <button v-else-if="coupon.claimed" class="btn-claimed" disabled>
                已领取
              </button>
              <button v-else class="btn-expired" disabled>
                已过期
              </button>
            </view>
          </view>
        </view>

        <view v-if="loading" class="loading-more">加载中...</view>
        <view v-if="!hasMore && filteredCoupons.length > 0" class="no-more">没有更多了</view>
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
import { onShow } from '@dcloudio/uni-app';
import { getAvailableCoupons, getMyCoupons, claimCoupon as claimCouponApi, type CouponTemplate, type CouponIssue } from '@/api/coupons';
import { getPublicDicts, type DictOption } from '@/api/dicts';
import { isLoggedIn } from '@/api/auth';

const currentTab = ref('all');
const loading = ref(false);
const hasMore = ref(false);

const tabs = ref<Array<{ label: string; value: string }>>([]);
const typeOptions = ref<DictOption[]>([]);
const availableCoupons = ref<CouponTemplate[]>([]);
const myCoupons = ref<CouponIssue[]>([]);

type CouponView = {
  id: number;
  name: string;
  type: string;
  valueText: string;
  valueUnit: string;
  condition: string;
  desc: string;
  time: string;
  claimed: boolean;
  expired: boolean;
};

const typeLabelMap = computed(() => {
  const map: Record<string, string> = {};
  for (const item of typeOptions.value) {
    map[item.value] = item.label;
  }
  return map;
});

const usableCoupons = computed(() => myCoupons.value.filter((c) => c.status === 'unused'));
const totalSavings = computed(() => {
  const total = usableCoupons.value.reduce((sum, c) => {
    if (c.coupon_type === 'discount') return sum;
    return sum + toNumber(c.value);
  }, 0);
  return total.toFixed(1);
});

const filteredCoupons = computed(() => {
  const list = couponViews.value;
  if (currentTab.value === 'all') return list;
  if (currentTab.value === 'mine') return list.filter((c) => c.claimed);
  return list.filter((c) => c.type === currentTab.value);
});

const couponViews = computed<CouponView[]>(() => {
  const claimedMap = new Map<number, number>();
  for (const issue of myCoupons.value) {
    const templateId = Number(issue.template_id);
    claimedMap.set(templateId, (claimedMap.get(templateId) || 0) + 1);
  }
  const now = Date.now();
  return availableCoupons.value.map((c) => {
    const perLimit = c.per_user_limit ?? null;
    const claimedCount = claimedMap.get(c.id) || Number(c.claimed_count || 0);
    const claimed = perLimit ? claimedCount >= perLimit : claimedCount > 0;
    const expired =
      c.status !== 'active' || (c.end_at ? new Date(c.end_at).getTime() < now : false);
    const typeLabel = typeLabelMap.value[c.coupon_type] || c.coupon_type;
    const { valueText, valueUnit } = formatValue(c);
    return {
      id: c.id,
      name: c.name,
      type: c.coupon_type,
      valueText,
      valueUnit,
      condition: buildCondition(c),
      desc: typeLabel,
      time: formatDateRange(c.start_at || null, c.end_at || null),
      claimed,
      expired,
    };
  });
});

async function loadBase() {
  try {
    const dicts = await getPublicDicts();
    typeOptions.value = dicts.coupon_type || [];
    tabs.value = [
      { label: '全部', value: 'all' },
      { label: '我的券', value: 'mine' },
      ...typeOptions.value.map((t) => ({ label: t.label, value: t.value })),
    ];
  } catch (error) {
    console.error('Failed to load dicts:', error);
    tabs.value = [
      { label: '全部', value: 'all' },
      { label: '我的券', value: 'mine' },
    ];
  }
}

onMounted(() => {
  loadBase();
  loadCoupons();
});

onShow(() => {
  loadCoupons();
});

function switchTab(tab: string) {
  currentTab.value = tab;
}

function formatDateRange(start: string | null, end: string | null) {
  if (!start && !end) return '长期有效';
  const fmt = (value: string | null) => {
    if (!value) return '';
    const d = new Date(value);
    if (Number.isNaN(d.getTime())) return value;
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return `${d.getFullYear()}.${mm}.${dd}`;
  };
  if (start && end) return `${fmt(start)} - ${fmt(end)}`;
  if (start) return `自 ${fmt(start)} 起`;
  return `有效期至 ${fmt(end)}`;
}

function toNumber(value: number | string | null | undefined) {
  const n = Number(value);
  return Number.isFinite(n) ? n : 0;
}

function formatValue(c: CouponTemplate) {
  if (c.coupon_type === 'discount') {
    const raw = toNumber(c.value);
    const discount = raw <= 1 ? raw * 10 : raw;
    const text = discount % 1 === 0 ? String(Math.trunc(discount)) : discount.toFixed(1);
    return { valueText: `${text}折`, valueUnit: '' };
  }
  if (c.coupon_type === 'shipping') {
    return { valueText: '免邮', valueUnit: '' };
  }
  const raw = toNumber(c.value);
  const text = raw % 1 === 0 ? String(Math.trunc(raw)) : raw.toFixed(2);
  return { valueText: text, valueUnit: '¥' };
}

function buildCondition(c: CouponTemplate) {
  const minSpend = toNumber(c.min_spend);
  if (c.coupon_type === 'shipping') return '免配送费';
  if (minSpend <= 0) return '无门槛';
  return `满${minSpend}可用`;
}

async function loadCoupons() {
  if (!isLoggedIn()) {
    availableCoupons.value = [];
    myCoupons.value = [];
    return;
  }
  loading.value = true;
  try {
    const [available, mine] = await Promise.all([getAvailableCoupons(), getMyCoupons()]);
    availableCoupons.value = available;
    myCoupons.value = mine;
  } catch (error) {
    console.error('Failed to load coupons:', error);
  } finally {
    loading.value = false;
  }
}

async function claimCoupon(coupon: CouponView) {
  if (!isLoggedIn()) {
    uni.navigateTo({ url: '/pages/auth/login' });
    return;
  }
  uni.showLoading({ title: '领取中...' });
  try {
    await claimCouponApi(coupon.id);
    uni.showToast({ title: '领取成功', icon: 'success' });
    await loadCoupons();
  } catch (e) {
    console.error('领取失败:', e);
  } finally {
    uni.hideLoading();
  }
}

function loadMore() {
  // 预留分页
}

function viewMyCoupons() {
  currentTab.value = 'mine';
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
