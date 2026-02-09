<template>
+  <view class="container fade-in">
    <!-- Hero Header (压缩高度) -->
    <view class="user-hero" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="hero-overlay"></view>

      <view class="header-nav">
        <text class="page-title">个人中心</text>
        <view class="top-icons">
          <uni-icons type="scan" size="22" color="#fff"></uni-icons>
          <uni-icons type="gear-filled" size="22" color="#fff" @click="handleSettings"></uni-icons>
        </view>
      </view>

      <view class="user-info-section" @click="checkLogin">
        <view class="avatar-box">
          <view class="avatar-rim"></view>
          <view class="avatar glass-light">
            <text class="emoji">{{ avatarEmoji }}</text>
          </view>
        </view>

        <view class="user-text">
          <text class="name">{{ displayName }}</text>
          <view class="membership-badge" v-if="userInfo && membership">
            <uni-icons type="vip-filled" size="14" color="#fcd34d"></uni-icons>
            <text>{{ tierLabel }} · 积分 {{ pointsText }}</text>
          </view>
          <text v-else class="login-prompt">济南同城 · 低空直送 · 点击立即登录</text>
        </view>
      </view>

      <view class="stats-grid">
        <view class="stat-card glass-light">
          <text class="val">￥{{ balanceText }}</text>
          <text class="label">我的余额</text>
        </view>
        <view class="stat-card glass-light">
          <text class="val">{{ couponsText }}</text>
          <text class="label">优惠券</text>
        </view>
        <view class="stat-card glass-light">
          <text class="val">{{ pointsText }}</text>
          <text class="label">鲜活积分</text>
        </view>
      </view>
    </view>

    <view class="main-body">
      <!-- 我的订单 -->
      <view class="section-card glass shadow-sm">
        <view class="section-header">
          <text class="s-title">我的订单</text>
          <view class="s-more" @click="goToOrders('all')">
            <text>全部订单</text>
            <uni-icons type="right" size="12" color="#94a3b8"></uni-icons>
          </view>
        </view>

        <view class="order-status-bar">
          <view class="status-item" v-for="s in orderStatus" :key="s.label" @click="goToOrders(s.type)">
            <view class="icon-wrap">
              <text class="icon-emoji">{{ s.emoji }}</text>
              <view class="badge" v-if="userInfo && s.count > 0">{{ s.count }}</view>
            </view>
            <text class="label">{{ s.label }}</text>
          </view>
        </view>
      </view>

      <!-- 会员卡 banner -->
      <view class="vip-card">
        <view class="vip-glow"></view>
        <view class="vip-info">
          <text class="v-title">LACC 尊享月卡</text>
          <text class="v-desc">无人机全城配送 0 元起 · 极速加急特权</text>
        </view>
        <view class="v-btn" @click="checkLogin">立即领券</view>
      </view>

      <!-- 功能菜单 -->
      <view class="menu-group">
        <view class="menu-item glass shadow-sm" v-for="(m, index) in menus" :key="index" @click="handleMenuClick(m)">
          <view class="m-left">
            <view class="m-icon-box" :style="{ background: m.color }">
              <uni-icons :type="m.icon" size="18" color="#fff"></uni-icons>
            </view>
            <text class="m-label">{{ m.label }}</text>
          </view>
          <uni-icons type="right" size="14" color="#cbd5e1"></uni-icons>
        </view>
      </view>

      <view class="logout-btn-wrap" v-if="userInfo">
        <view class="logout-btn" @click="handleLogout">退出登录</view>
      </view>
    </view>

    <view class="footer-note">—— 济南低空冷链 · 守护每一份鲜活 ——</view>
    <view class="safe-area-pad"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { onShow } from '@dcloudio/uni-app';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getUserInfo, isLoggedIn, logout, type User } from '@/api/auth';
import { getMyMembership, type Membership } from '@/api/membership';

const { statusBarHeight } = useSystemInfo();

const userInfo = ref<User | null>(null);
const membership = ref<Membership | null>(null);
const stats = ref({ balance: 0, coupons: 0, points: 0 });

const orderStatus = [
  { label: '待付款', emoji: '💳', type: 'pending', count: 0 },
  { label: '待接单', emoji: '📦', type: 'wait', count: 0 },
  { label: '配送中', emoji: '🛩️', type: 'shipping', count: 0 },
  { label: '已完成', emoji: '✅', type: 'done', count: 0 },
  { label: '售后/退款', emoji: '🧾', type: 'refund', count: 0 },
];

const menus = [
  { label: '配送地址管理', icon: 'location-filled', color: '#6366f1' },
  { label: '温控偏好设置', icon: 'snow', color: '#10b981' },
  { label: '冷链物流追踪', icon: 'map-filled', color: '#3b82f6' },
  { label: '我的优惠券', icon: 'gift-filled', color: '#f43f5e' },
  { label: '飞行高度限制查询', icon: 'info-filled', color: '#f59e0b' },
  { label: '在线客服', icon: 'chat-filled', color: '#8b5cf6' },
];

function formatInt(value: number): string {
  const n = Number.isFinite(value) ? Math.max(0, Math.trunc(value)) : 0;
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

const avatarEmoji = computed(() => {
  if (!userInfo.value) return '👥';
  const pool = ['👨‍🚀', '👩‍🚀', '👨‍💼', '👩‍💼'];
  const idx = (userInfo.value.id || 0) % pool.length;
  return pool[idx];
});

const displayName = computed(() => {
  if (!userInfo.value) return '登录 LACC 开启鲜活';
  return userInfo.value.name || userInfo.value.phone;
});

const tierLabel = computed(() => {
  const tier = membership.value?.tier;
  if (tier === 'platinum') return '铂金会员';
  if (tier === 'gold') return '黄金会员';
  if (tier === 'silver') return '白银会员';
  return '青铜会员';
});

const balanceText = computed(() => {
  const v = Number.isFinite(stats.value.balance) ? Math.max(0, stats.value.balance) : 0;
  const fixed = v.toFixed(1);
  return fixed.endsWith('.0') ? fixed.slice(0, -2) : fixed;
});
const couponsText = computed(() => formatInt(stats.value.coupons));
const pointsText = computed(() => formatInt(stats.value.points));

function checkLogin() {
  if (!userInfo.value) {
    uni.navigateTo({ url: '/pages/auth/login' });
  }
}

function handleSettings() {
  if (!userInfo.value) return checkLogin();
  uni.showActionSheet({
    itemList: ['个人资料', '隐私设置', '关于我们'],
    success: (res) => {
      console.log('Select:', res.tapIndex);
    },
  });
}

function goToOrders(type: string) {
  if (!userInfo.value) return checkLogin();
  console.log('Go to orders:', type);
}

function handleMenuClick(menu: any) {
  if (!userInfo.value) return checkLogin();
  uni.showToast({ title: `功能「${menu.label}」开发中`, icon: 'none' });
}

function handleLogout() {
  uni.showModal({
    title: '退出确认',
    content: '退出登录后将无法同步订单与会员权益。',
    confirmColor: '#f43f5e',
    success: (res) => {
      if (res.confirm) {
        logout();
        userInfo.value = null;
        membership.value = null;
        stats.value = { balance: 0, coupons: 0, points: 0 };
        uni.showToast({ title: '已安全退出', icon: 'success' });
      }
    },
  });
}

async function refreshUserContext() {
  if (!isLoggedIn()) {
    userInfo.value = null;
    membership.value = null;
    stats.value = { balance: 0, coupons: 0, points: 0 };
    return;
  }

  try {
    const user = await getUserInfo();
    userInfo.value = user;
    uni.setStorageSync('userInfo', user);
  } catch {
    userInfo.value = null;
    membership.value = null;
    stats.value = { balance: 0, coupons: 0, points: 0 };
    return;
  }

  // 未登录显示 0；登录后根据账户同步（当前实现：积分来自会员系统）
  stats.value.balance = 0;
  stats.value.coupons = 0;

  try {
    membership.value = await getMyMembership();
    stats.value.points = Number(membership.value?.points || 0);
  } catch {
    membership.value = null;
    stats.value.points = 0;
  }
}

onShow(() => {
  refreshUserContext();
});

onMounted(() => {
  refreshUserContext();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
}

.user-hero {
  height: 480rpx;
  background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
  position: relative;
  padding: 32rpx;
  color: #fff;
  overflow: hidden;

  .hero-overlay {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(circle at 20% 30%, rgba(99, 102, 241, 0.15) 0%, transparent 40%),
      radial-gradient(circle at 80% 70%, rgba(16, 185, 129, 0.1) 0%, transparent 40%);
  }
}

.header-nav {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 2;
  margin-bottom: 32rpx;

  .page-title {
    font-size: 34rpx;
    font-weight: 800;
    letter-spacing: 2rpx;
  }

  .top-icons {
    display: flex;
    gap: 40rpx;
  }
}

.user-info-section {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 26rpx;
  margin-bottom: 28rpx;

  .avatar-box {
    position: relative;
    width: 112rpx;
    height: 112rpx;

    .avatar-rim {
      position: absolute;
      inset: -6rpx;
      border: 4rpx solid rgba(255, 255, 255, 0.2);
      border-radius: 50%;
    }

    .avatar {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      display: grid;
      place-items: center;

      .emoji {
        font-size: 56rpx;
      }
    }
  }

  .user-text {
    .name {
      font-size: 34rpx;
      font-weight: 900;
      display: block;
    }

    .membership-badge {
      display: inline-flex;
      align-items: center;
      gap: 8rpx;
      margin-top: 10rpx;
      padding: 6rpx 18rpx;
      background: rgba(255, 255, 255, 0.1);
      backdrop-filter: blur(4px);
      border-radius: 99rpx;

      text {
        font-size: 20rpx;
        color: #fcd34d;
        font-weight: 700;
      }
    }

    .login-prompt {
      font-size: 24rpx;
      color: rgba(255, 255, 255, 0.65);
      font-weight: 600;
      margin-top: 10rpx;
    }
  }
}

.stats-grid {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16rpx;

  .stat-card {
    padding: 18rpx 16rpx;
    border-radius: 28rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6rpx;

    .val {
      font-size: 28rpx;
      font-weight: 900;
      color: #fff;
    }

    .label {
      font-size: 20rpx;
      color: rgba(255, 255, 255, 0.6);
      font-weight: 700;
    }
  }
}

.main-body {
  margin-top: -24rpx;
  padding: 0 32rpx;
  position: relative;
  z-index: 10;
}

.section-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 44rpx;
  margin-bottom: 32rpx;
  overflow: hidden;

  .section-header {
    padding: 32rpx 40rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(0, 0, 0, 0.03);

    .s-title {
      font-size: 30rpx;
      font-weight: 900;
      color: #1e1b4b;
    }

    .s-more {
      display: flex;
      align-items: center;
      gap: 8rpx;

      text {
        font-size: 22rpx;
        color: #94a3b8;
        font-weight: 600;
      }
    }
  }
}

.order-status-bar {
  display: flex;
  justify-content: space-between;
  padding: 36rpx 40rpx;

  .status-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 14rpx;
    flex: 1;

    .icon-wrap {
      position: relative;

      .icon-emoji {
        font-size: 44rpx;
      }

      .badge {
        position: absolute;
        top: -12rpx;
        right: -12rpx;
        background: #f43f5e;
        color: #fff;
        font-size: 18rpx;
        font-weight: 900;
        padding: 2rpx 10rpx;
        border-radius: 20rpx;
        border: 2rpx solid #fff;
      }
    }

    .label {
      font-size: 22rpx;
      color: #475569;
      font-weight: 700;
    }
  }
}

.vip-card {
  height: 140rpx;
  background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 100%);
  border-radius: 36rpx;
  margin-bottom: 40rpx;
  padding: 0 40rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
  box-shadow: 0 20rpx 40rpx rgba(30, 27, 75, 0.15);

  .vip-glow {
    position: absolute;
    top: -50%;
    right: -20%;
    width: 300rpx;
    height: 300rpx;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.4) 0%, transparent 70%);
  }

  .vip-info {
    position: relative;
    z-index: 2;

    .v-title {
      font-size: 30rpx;
      font-weight: 900;
      color: #fff;
      display: block;
    }

    .v-desc {
      font-size: 20rpx;
      color: rgba(255, 255, 255, 0.7);
      font-weight: 600;
      margin-top: 4rpx;
    }
  }

  .v-btn {
    position: relative;
    z-index: 2;
    padding: 12rpx 32rpx;
    background: #fcd34d;
    color: #1e1b4b;
    border-radius: 99rpx;
    font-size: 22rpx;
    font-weight: 900;
  }
}

.menu-group {
  margin-bottom: 48rpx;
}

.menu-item {
  background: #fff;
  padding: 32rpx 40rpx;
  border-radius: 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;

  .m-left {
    display: flex;
    align-items: center;
    gap: 32rpx;

    .m-icon-box {
      width: 72rpx;
      height: 72rpx;
      border-radius: 20rpx;
      display: grid;
      place-items: center;
    }

    .m-label {
      font-size: 28rpx;
      font-weight: 800;
      color: #1e1b4b;
    }
  }
}

.logout-btn-wrap {
  padding: 40rpx 0;

  .logout-btn {
    height: 100rpx;
    border-radius: 50rpx;
    background: #fff;
    border: 1px solid #f1f5f9;
    color: #f43f5e;
    font-size: 28rpx;
    font-weight: 800;
    display: grid;
    place-items: center;
    box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.02);
  }
}

.footer-note {
  text-align: center;
  padding: 60rpx 0;
  font-size: 22rpx;
  color: #cbd5e1;
  font-weight: 600;
  letter-spacing: 2rpx;
}

.safe-area-pad {
  height: 60rpx;
  @include safe-bottom;
}
</style>
