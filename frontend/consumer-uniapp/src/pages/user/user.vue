<template>
  <view class="container fade-in">
    <!-- Immersive Header (Compressed Height) -->
    <view class="user-hero" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="hero-bg">
        <view class="mesh-1"></view>
        <view class="mesh-2"></view>
      </view>
      
      <view class="header-nav">
        <text class="page-title">个人中心</text>
        <view class="top-icons">
          <uni-icons type="scan" size="22" color="#fff"></uni-icons>
          <uni-icons type="gear-filled" size="22" color="#fff" @click="handleSettings"></uni-icons>
        </view>
      </view>

      <view class="user-info-section" @click="handleAvatarClick">
        <view class="avatar-group">
          <view class="avatar-glow"></view>
          <view class="avatar glass-light">
            <image v-if="avatarUrl" class="avatar-img" :src="avatarUrl" mode="aspectFill" />
            <text v-else class="emoji">{{ avatarEmoji }}</text>
          </view>
        </view>

        <view class="user-meta">
          <text class="name">{{ displayName }}</text>
          <view class="badge-row" v-if="userInfo && membership">
            <view class="tier-tag">
              <uni-icons type="vip-filled" size="12" color="#fcd34d"></uni-icons>
              <text>{{ tierLabel }}</text>
            </view>
          </view>
          <text v-else class="login-tips">探索极速鲜活之旅</text>
        </view>
      </view>

      <!-- Stats Pill Overlay -->
      <view class="stats-pills">
        <view class="pill glass-light" v-for="s in [
          { val: '¥' + balanceText, label: '账户余额' },
          { val: couponsText, label: '优惠券' },
          { val: pointsText, label: '鲜活积分' }
        ]" :key="s.label">
          <text class="v">{{ s.val }}</text>
          <text class="l">{{ s.label }}</text>
        </view>
      </view>
    </view>

    <view class="main-body">
      <!-- Order Quick Entry -->
      <view class="feature-card glass-modern">
        <view class="card-head">
          <text class="title">我的订单</text>
          <view class="more" @click="goToOrders('all')">
            <text>查看全部</text>
            <uni-icons type="right" size="10" color="#94a3b8"></uni-icons>
          </view>
        </view>
        
        <view class="order-grid">
          <view class="grid-item" v-for="s in orderStatus" :key="s.label" @click="goToOrders(s.status)">
            <view class="icon-sq">
              <text class="emoji">{{ s.emoji }}</text>
              <view class="badge" v-if="userInfo && s.count > 0">{{ s.count }}</view>
            </view>
            <text class="label">{{ s.label }}</text>
          </view>
        </view>
      </view>

      <!-- Premium Membership Banner -->
      <view class="vip-banner shadow-premium">
        <view class="vip-content">
          <view class="vip-text">
            <text class="t1">{{ membershipBanner.title }}</text>
            <text class="t2">{{ membershipBanner.desc }}</text>
          </view>
        <view class="vip-btn pressable" @click="checkLogin">{{ membershipBanner.action }}</view>
        </view>
        <view class="uav-shadow">🛸</view>
      </view>

      <!-- Tool Grid (Newly Designed) -->
      <view class="tools-section">
        <text class="tool-title">常用工具</text>
        <view class="tool-grid">
          <view class="tool-pill glass" v-for="(m, index) in menus" :key="index" @click="handleMenuClick(m)">
            <image class="tool-icon-img" :src="m.icon" mode="aspectFit"></image>
            <text class="tool-label">{{ m.label }}</text>
          </view>
        </view>
      </view>

      <view class="logout-section" v-if="userInfo">
        <view class="btn-logout pressable" @click="handleLogout">
          <uni-icons type="undo-filled" size="18" color="#f43f5e"></uni-icons>
          <text>退出登录</text>
        </view>
      </view>
    </view>

    <view class="footer-sign">LACC · 低空冷链 · 济南同城</view>
    <view class="safe-bottom"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import { onShow } from '@dcloudio/uni-app';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getAppConfig, type AppConfig } from '@/api/app-config';
import { getUserInfo, isLoggedIn, logout, type User } from '@/api/auth';
import { getUserSummary, type UserSummary } from '@/api/user';
import { getMyMembership, getMembershipTiers, type Membership, type MembershipTier } from '@/api/membership';
import { getMyAvatarUrl, uploadMyAvatar } from '@/api/files';

const { statusBarHeight } = useSystemInfo();

const userInfo = ref<User | null>(null);
const membership = ref<Membership | null>(null);
const membershipTiers = ref<MembershipTier[]>([]);
const avatarUrl = ref<string>('');
const stats = ref({ balance: 0.0, coupons: 0, points: 0 });
const appConfig = ref<AppConfig | null>(null);
const orderStatusBase = ref<Array<{ label: string; emoji: string; status: string }>>([]);
const orderStatus = ref<Array<{ label: string; emoji: string; status: string; count: number }>>([]);
const menus = ref<Array<{ label: string; icon: string; route: string }>>([]);
const membershipBanner = ref({ title: '', desc: '', action: '' });
const tierLabels = ref<Record<string, string>>({});
const avatarEmojis = ref<string[]>([]);

function formatInt(value: number): string {
  const n = Number.isFinite(value) ? Math.max(0, Math.trunc(value)) : 0;
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

const avatarEmoji = computed(() => {
  if (!userInfo.value) return '👥';
  const pool = avatarEmojis.value.length ? avatarEmojis.value : ['👤'];
  return pool[(userInfo.value.id || 0) % pool.length];
});

const displayName = computed(() => {
  if (!userInfo.value) return '未登录用户';
  return userInfo.value.name || userInfo.value.phone;
});

const tierLabelMap = computed(() => {
  const map: Record<string, string> = {};
  for (const tier of membershipTiers.value) {
    map[tier.code] = tier.name;
  }
  return Object.keys(map).length ? map : tierLabels.value;
});

const tierLabel = computed(() => {
  if (membership.value?.tier_name) return membership.value.tier_name;
  const tier = membership.value?.tier ?? '';
  return tierLabelMap.value[tier] ?? '普通会员';
});

const balanceText = computed(() => (stats.value.balance || 0).toFixed(1));
const couponsText = computed(() => formatInt(stats.value.coupons || 0));
const pointsText = computed(() => formatInt(stats.value.points || 0));

function applyOrderCounts(counts: Record<string, number>) {
  orderStatus.value = orderStatusBase.value.map((item) => ({
    ...item,
    count: counts[item.status] || 0,
  }));
}

async function loadConfig() {
  try {
    const config = await getAppConfig();
    appConfig.value = config;
    orderStatusBase.value = config.user_center?.order_status || [];
    applyOrderCounts({});
    menus.value = config.user_center?.menus || [];
    membershipBanner.value = config.user_center?.membership_banner || membershipBanner.value;
    tierLabels.value = config.user_center?.tier_labels || {};
    avatarEmojis.value = config.user_center?.avatar_emojis || [];
  } catch (e) {
    console.error('Failed to load app config:', e);
  }
}

async function loadMembershipTiers() {
  try {
    membershipTiers.value = await getMembershipTiers();
  } catch (e) {
    console.error('Failed to load membership tiers:', e);
  }
}

function checkLogin() {
  if (!userInfo.value) uni.navigateTo({ url: '/pages/auth/login' });
}

function handleSettings() {
  if (!userInfo.value) return checkLogin();
  uni.showActionSheet({ itemList: ['修改资料', '账户安全', '注销账户'], success: (r) => console.log(r) });
}

function goToOrders(type: string) {
  if (!userInfo.value) return checkLogin();
  uni.navigateTo({ url: `/pages/user/order-list?status=${type}` });
}

function handleMenuClick(menu: any) {
  if (!userInfo.value) return checkLogin();
  if (menu.route) {
    uni.navigateTo({ url: menu.route });
  }
}

function handleLogout() {
  uni.showModal({
    title: '退出登录',
    content: '确认退出 LACC 吗？',
    confirmColor: '#f43f5e',
    success: (res) => {
      if (res.confirm) {
        logout();
        userInfo.value = null;
        membership.value = null;
        stats.value = { balance: 0, coupons: 0, points: 0 };
        applyOrderCounts({});
        uni.showToast({ title: '已安全退出', icon: 'success' });
      }
    }
  });
}

async function refreshUserContext() {
  if (!isLoggedIn()) {
    userInfo.value = null;
    membership.value = null;
    stats.value = { balance: 0, coupons: 0, points: 0 };
    applyOrderCounts({});
    return;
  }
  try {
    const user = await getUserInfo();
    userInfo.value = user;
    membership.value = await getMyMembership();
    stats.value.points = membership.value?.points || 0;
    avatarUrl.value = await getMyAvatarUrl();
    const summary = await getUserSummary();
    stats.value.balance = summary.balance || 0;
    stats.value.coupons = summary.coupons || 0;
    stats.value.points = summary.points || stats.value.points;
    applyOrderCounts(summary.order_counts || {});
  } catch (e) {
    console.error(e);
  }
}

async function handleAvatarClick() {
  if (!userInfo.value) return checkLogin();
  uni.showActionSheet({
    itemList: ['更换头像'],
    success: async () => {
      const res = await uni.chooseImage({ count: 1, sizeType: ['compressed'] });
      const path = res.tempFilePaths?.[0];
      if (!path) return;
      await uploadMyAvatar(path);
      avatarUrl.value = await getMyAvatarUrl();
      uni.showToast({ title: '头像已更新', icon: 'success' });
    },
  });
}

onShow(() => refreshUserContext());
onMounted(() => {
  loadConfig();
  loadMembershipTiers();
  refreshUserContext();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
  padding: 0;
  padding-bottom: 40rpx;
}

.user-hero {
  height: 440rpx; // Compressed height
  background: linear-gradient(135deg, #1e1b4b 0%, #312e81 55%, #1d4ed8 120%);
  position: relative;
  padding: 32rpx 40rpx;
  color: #fff;
  overflow: visible;

  .hero-bg {
    position: absolute;
    inset: 0;
    overflow: hidden;
    .mesh-1 {
      position: absolute;
      top: -100rpx;
      right: -100rpx;
      width: 400rpx;
      height: 400rpx;
      background: #6366f1;
      filter: blur(80px);
      opacity: 0.3;
    }
    .mesh-2 {
      position: absolute;
      bottom: -150rpx;
      left: -100rpx;
      width: 400rpx;
      height: 400rpx;
      background: #10b981;
      filter: blur(80px);
      opacity: 0.2;
    }
  }
}

.header-nav {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 5;
  margin-bottom: 40rpx;
  .page-title { font-size: 36rpx; font-weight: 800; letter-spacing: 2rpx; }
  .top-icons { display: flex; gap: 32rpx; }
}

.user-info-section {
  position: relative;
  z-index: 5;
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-bottom: 40rpx;

  .avatar-group {
    position: relative;
    width: 120rpx;
    height: 120rpx;
    .avatar-glow {
      position: absolute;
      inset: -4rpx;
      border-radius: 50%;
      background: linear-gradient(135deg, #6366f1, #10b981);
      opacity: 0.6;
    }
    .avatar {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      display: grid;
      place-items: center;
      overflow: hidden;
      .avatar-img { width: 100%; height: 100%; }
      .emoji { font-size: 60rpx; }
    }
  }

  .user-meta {
    .name { font-size: 38rpx; font-weight: 900; color: #fff; }
    .badge-row {
      margin-top: 12rpx;
      .tier-tag {
        display: inline-flex;
        align-items: center;
        gap: 8rpx;
        padding: 4rpx 16rpx;
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(8px);
        border-radius: 99rpx;
        text { font-size: 20rpx; font-weight: 800; color: #fcd34d; }
      }
    }
    .login-tips { font-size: 24rpx; color: rgba(255,255,255,0.6); margin-top: 8rpx; }
  }
}

.stats-pills {
  position: absolute;
  bottom: -44rpx; // Hanging effect
  left: 32rpx;
  right: 32rpx;
  display: flex;
  justify-content: space-between;
  gap: 20rpx;
  z-index: 10;

  .pill {
    flex: 1;
    padding: 24rpx 16rpx;
    border-radius: 32rpx;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 4rpx;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(10px);
    box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.05);
    .v { font-size: 30rpx; font-weight: 900; color: #1e1b4b; }
    .l { font-size: 20rpx; color: #94a3b8; font-weight: 700; }
  }
}

.main-body {
  padding: 96rpx 32rpx 0; // Give room for the hanging stats pills
}

.feature-card {
  background: #fff;
  border-radius: 44rpx;
  padding: 40rpx;
  margin-bottom: 32rpx;
  box-shadow: 0 4rpx 20rpx rgba(0,0,0,0.02);

  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 32rpx;
    .title { font-size: 32rpx; font-weight: 900; color: #1e1b4b; }
    .more {
      display: flex;
      align-items: center;
      gap: 4rpx;
      text { font-size: 22rpx; color: #94a3b8; font-weight: 700; }
    }
  }
}

.order-grid {
  display: flex;
  justify-content: space-between;
  .grid-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16rpx;
    .icon-sq {
      width: 90rpx;
      height: 90rpx;
      background: #f8fafc;
      border-radius: 28rpx;
      display: grid;
      place-items: center;
      position: relative;
      .emoji { font-size: 44rpx; }
      .badge {
        position: absolute;
        top: -8rpx;
        right: -8rpx;
        background: #f43f5e;
        color: #fff;
        padding: 2rpx 10rpx;
        border-radius: 20rpx;
        font-size: 18rpx;
        font-weight: 900;
        border: 4rpx solid #fff;
      }
    }
    .label { font-size: 22rpx; color: #64748b; font-weight: 800; }
  }
}

.vip-banner {
  height: 160rpx;
  background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
  border-radius: 40rpx;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  padding: 0 40rpx;
  margin-bottom: 40rpx;

  .vip-content {
    flex: 1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 2;
    .vip-text {
      .t1 { font-size: 32rpx; font-weight: 900; color: #fff; display: block; }
      .t2 { font-size: 22rpx; color: rgba(255,255,255,0.6); margin-top: 4rpx; }
    }
    .vip-btn {
      padding: 14rpx 32rpx;
      background: #fcd34d;
      color: #1e1b4b;
      border-radius: 99rpx;
      font-size: 24rpx;
      font-weight: 900;
    }
  }
  .uav-shadow {
    position: absolute;
    right: -20rpx;
    bottom: -10rpx;
    font-size: 120rpx;
    opacity: 0.1;
    transform: rotate(-15deg);
  }
}

.tools-section {
  .tool-title { font-size: 32rpx; font-weight: 900; color: #1e1b4b; margin: 40rpx 0 24rpx 8rpx; display: block; }
  .tool-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20rpx;
    .tool-pill {
      background: #fff;
      padding: 24rpx;
      border-radius: 36rpx;
      display: flex;
      align-items: center;
      gap: 24rpx;
      transition: transform 0.2s;
      &:active { transform: scale(0.96); }
      .tool-icon-img {
        width: 44rpx;
        height: 44rpx;
        transition: all 0.2s ease;
      }
      .tool-pill:active .tool-icon-img {
        transform: scale(0.9);
      }
      .tool-label { font-size: 26rpx; font-weight: 800; color: #334155; }
    }
  }
}

.logout-section {
  margin-top: 60rpx;
  .btn-logout {
    height: 104rpx;
    background: #fff;
    border-radius: 52rpx;
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16rpx;
    border: 3rpx solid #fee2e2;
    text { color: #f43f5e; font-size: 28rpx; font-weight: 900; }
  }
}

.footer-sign {
  text-align: center;
  padding: 60rpx 0;
  font-size: 22rpx;
  color: #cbd5e1;
  font-weight: 700;
  letter-spacing: 4rpx;
}

.safe-bottom { height: env(safe-area-inset-bottom); }
</style>
