<template>
  <view class="user-page lg-page">
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>

    <scroll-view scroll-y class="page-scroll" show-scrollbar="false">
      <!-- ===== Header Block (Refined Luxe) ===== -->
      <view class="header-block" :style="{ paddingTop: (statusBarHeight + 10) + 'px' }">
        
        <!-- Profile Row -->
        <view class="profile-row">
          <view class="avatar-wrap">
            <view class="avatar-glass">
              <view class="avatar-inner">
                <text class="avatar-letter" v-if="userStore.isLoggedIn">{{ avatarLetter }}</text>
                <text class="avatar-letter" v-else>?</text>
              </view>
            </view>
            <view class="level-indicator" v-if="userStore.isLoggedIn" :class="memberLevel.style">
              <text>{{ memberLevel.icon }}</text>
            </view>
          </view>
          
          <view class="profile-content" v-if="userStore.isLoggedIn">
            <view class="name-box">
              <text class="user-nickname">{{ userStore.userInfo?.name || '终端用户' }}</text>
              <view class="tier-pill lg-tag lg-tag-blue">
                <text>{{ memberLevel.label }}</text>
              </view>
            </view>
            <text class="user-id">ID: 100{{ userStore.userInfo?.id || '888' }}</text>
            <text class="time-greeting">{{ greetingText }}，探索今日新鲜</text>
          </view>
          
          <view class="profile-content" v-else @tap="goLogin">
            <text class="user-nickname">未登录</text>
            <text class="time-greeting">点击此处开启极速冷链之旅</text>
          </view>
        </view>

        <!-- Micro-Stats Plate -->
        <view class="stats-plate-glass" v-if="userStore.isLoggedIn">
          <view class="stat-unit" @tap="goOrders('')">
            <text class="val">{{ summary.total_orders || 0 }}</text>
            <text class="lab">我的订单</text>
          </view>
          <view class="v-line"></view>
          <view class="stat-unit" @tap="goCoupons">
            <text class="val">{{ summary.coupons || 0 }}</text>
            <text class="lab">优惠券</text>
          </view>
          <view class="v-line"></view>
          <view class="stat-unit" @tap="goMember">
            <text class="val">{{ summary.points || 0 }}</text>
            <text class="lab">会员积分</text>
          </view>
          <view class="v-line"></view>
          <view class="stat-unit">
            <text class="val">¥{{ (summary.balance || 0).toFixed(1) }}</text>
            <text class="lab">钱包余额</text>
          </view>
        </view>
      </view>

      <!-- ===== Content Cards Area ===== -->
      <view class="cards-area">
        <!-- Order Tracking Card -->
        <view class="lg-card section-card">
          <view class="section-head">
            <view class="h-left">
              <text class="h-title">配送动态</text>
              <view class="h-dot"></view>
            </view>
            <text class="h-link" @tap="goOrders('')">全部订单 ›</text>
          </view>
          
          <view class="order-nav">
            <view class="nav-item" @tap="goOrders('pending_payment')">
              <view class="nav-icon"><text>💰</text></view>
              <text class="nav-lab">待付款</text>
              <view class="nav-dot" v-if="summary.pending_payment"></view>
            </view>
            <view class="nav-item" @tap="goOrders('pending_shipment')">
              <view class="nav-icon"><text>📦</text></view>
              <text class="nav-lab">待出库</text>
              <view class="nav-dot" v-if="summary.pending_shipment"></view>
            </view>
            <view class="nav-item" @tap="goOrders('in_delivery')">
              <view class="nav-icon active-drone"><text>🚁</text></view>
              <text class="nav-lab">配送中</text>
              <view class="nav-dot shine" v-if="summary.in_delivery"></view>
            </view>
            <view class="nav-item" @tap="goOrders('completed')">
              <view class="nav-icon"><text>✨</text></view>
              <text class="nav-lab">已完成</text>
            </view>
          </view>
        </view>

        <!-- Service Menu Area -->
        <view class="menu-area">
          <view class="menu-btn-card" @tap="goAddress">
            <view class="m-prefix"><text>📍</text></view>
            <text class="m-label">收货地址管理</text>
            <text class="m-suffix">›</text>
          </view>
          
          <view class="menu-btn-card" @tap="goCoupons">
            <view class="m-prefix"><text>🎫</text></view>
            <text class="m-label">领券中心</text>
            <text class="m-suffix">›</text>
          </view>
          
          <view class="menu-btn-card" @tap="goMember">
            <view class="m-prefix"><text>💎</text></view>
            <text class="m-label">超级会员权益</text>
            <text class="m-suffix">›</text>
          </view>
          
          <view class="menu-btn-card">
            <view class="m-prefix"><text>💬</text></view>
            <text class="m-label">在线智能客服</text>
            <text class="m-suffix">›</text>
          </view>
        </view>

        <!-- Logout with Red Glow -->
        <view class="logout-sect" v-if="userStore.isLoggedIn">
          <view class="logout-btn-red" @tap="handleLogout">
            <text>退出登录</text>
          </view>
        </view>

        <view class="version-info">
          <text>Version 2.5.0 (Vibrant Glass)</text>
        </view>

        <view class="list-bottom-spacer"></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const statusBarHeight = ref(44)
uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

const summary = ref<any>({})

const avatarLetter = computed(() => {
  const n = userStore.userInfo?.name || ''
  return n ? n[0].toUpperCase() : 'U'
})

const greetingText = computed(() => {
  const h = new Date().getHours()
  if (h >= 3 && h < 8) return '早上好'
  if (h >= 8 && h < 12) return '上午好'
  if (h >= 12 && h < 17) return '下午好'
  return '晚上好'
})

const memberLevel = computed(() => {
  const p = summary.value.points || 0
  if (p >= 10000) return { label: '钻石', style: 'lvl-diamond', icon: '💎' }
  if (p >= 5000) return { label: '白金', style: 'lvl-gold', icon: '🥇' }
  if (p >= 1000) return { label: '黄金', style: 'lvl-silver', icon: '🥈' }
  return { label: '白银', style: 'lvl-bronze', icon: '🥉' }
})

async function loadSummary() {
  if (!userStore.isLoggedIn) return
  try {
    await userStore.fetchUserInfo()
    await userStore.fetchSummary()
    const s: any = userStore.summary || {}
    summary.value = {
      ...s,
      pending_payment: s.order_counts?.created || 0,
      pending_shipment: s.order_counts?.paid || 0,
      in_delivery: s.order_counts?.dispatched || 0
    }
  } catch {}
}

function goLogin() { uni.navigateTo({ url: '/pages/login/login' }) }
function goOrders(s: string) {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: `/pages/order/list?status=${s}` })
}
function goAddress() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/address/list' })
}
function goCoupons() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/coupon/list' })
}
function goMember() {
  if (!userStore.requireLogin()) return
  uni.navigateTo({ url: '/pages/member/index' })
}
function handleLogout() {
  uni.showModal({
    title: '确认', content: '登出您的会员账号？', confirmColor: '#f43f5e',
    success: (r: any) => {
      if (r.confirm) {
        userStore.logout()
        summary.value = {}
        uni.showToast({ title: '已安全退出', icon: 'none' })
      }
    },
  })
}

onShow(loadSummary)
</script>

<style scoped>
.user-page {
  min-height: 100vh;
}
.page-scroll { height: 100vh; }

/* ====== Header Block ====== */
.header-block {
  position: relative;
  padding-bottom: 80rpx;
  overflow: hidden;
  z-index: 10;
}
.brand-logo-wrap {
  display: flex; justify-content: center; margin-bottom: 20rpx;
}
.brand-logo {
  height: 80rpx; width: 200rpx; opacity: 0.9;
}

.profile-row {
  display: flex; align-items: center;
  padding: 40rpx 48rpx 0;
  position: relative; z-index: 10;
}

.avatar-wrap { position: relative; margin-right: 32rpx; }
.avatar-glass {
  width: 136rpx; height: 136rpx;
  background: rgba(255,255,255,0.25);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  padding: 8rpx; border-radius: 50%;
  border: 1px solid rgba(255,255,255,0.35);
  box-shadow: 0 12rpx 32rpx rgba(100,120,160,0.12);
}
.avatar-inner {
  width: 100%; height: 100%;
  background: rgba(59, 130, 246, 0.85);
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
}
.avatar-letter { color: #fff; font-size: 52rpx; font-weight: 800; }

.level-indicator {
  position: absolute; bottom: 0; right: 0;
  width: 44rpx; height: 44rpx;
  background: rgba(255,255,255,0.9);
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-size: 24rpx; border: 2rpx solid rgba(255,255,255,0.8);
}

.profile-content { flex: 1; }
.name-box { display: flex; align-items: center; gap: 16rpx; }
.user-nickname { font-size: 44rpx; font-weight: 900; color: #1e293b; letter-spacing: 1rpx; }
.tier-pill { padding: 4rpx 20rpx; }

.user-id { font-size: 24rpx; color: #64748b; margin-top: 10rpx; display: block; font-family: monospace; font-weight: 600; }
.time-greeting { font-size: 24rpx; color: #94a3b8; margin-top: 6rpx; display: block; font-weight: 500; }

/* Stats Plate */
.stats-plate-glass {
  margin: 48rpx 32rpx 0;
  padding: 40rpx 0;
  display: flex; align-items: center;
  background: #ffffff;
  border-radius: 24rpx;
  box-shadow: 0 8rpx 24rpx rgba(0,0,0,0.06);
}
.stat-unit { flex: 1; display: flex; flex-direction: column; align-items: center; }
.stat-unit:active { transform: scale(0.95); opacity: 0.7; }
.stat-unit .val { font-size: 36rpx; font-weight: 900; color: #1e293b; }
.stat-unit .lab { font-size: 22rpx; color: #64748b; margin-top: 8rpx; font-weight: 700; }
.v-line { width: 1px; height: 48rpx; background: rgba(100,120,160,0.1); }

/* ====== Cards Area ====== */
.cards-area {
  margin-top: -32rpx;
  padding: 40rpx 32rpx;
  position: relative; z-index: 15;
}

.section-card {
  padding: 40rpx;
  margin-bottom: 32rpx;
}
/* Disable card click effect for this section */
.section-card:active {
  transform: none !important;
}

.section-head {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 48rpx;
}
.h-left { display: flex; align-items: center; gap: 12rpx; }
.h-title { font-size: 32rpx; font-weight: 900; color: #1e293b; }
.h-dot { width: 12rpx; height: 12rpx; border-radius: 50%; background: #3b82f6; box-shadow: 0 0 16rpx rgba(59,130,246,0.5); }
.h-link { font-size: 24rpx; color: #94a3b8; font-weight: 700; }

.order-nav { display: flex; justify-content: space-between; }
.nav-item {
  display: flex; flex-direction: column; align-items: center; gap: 16rpx;
  transition: transform 0.2s cubic-bezier(0.25, 0.8, 0.25, 1);
}
.nav-item:active {
  transform: scale(0.9);
}

.nav-icon {
  width: 100rpx; height: 100rpx;
  background: rgba(248,250,252,0.6);
  backdrop-filter: blur(12px);
  display: flex; align-items: center; justify-content: center;
  border-radius: 32rpx; font-size: 44rpx;
  border: 1px solid rgba(255,255,255,0.6);
  transition: all 0.3s var(--lg-bezier);
}
.nav-item:active .nav-icon { 
  background: rgba(255,255,255,0.9);
  border-color: #fff;
  box-shadow: 0 0 20rpx rgba(255,255,255,0.5);
}

.nav-icon.active-drone { 
  background: linear-gradient(135deg, rgba(219,234,254,0.6), rgba(191,219,254,0.4));
}
.nav-lab { font-size: 24rpx; font-weight: 700; color: #475569; }
.nav-dot {
  position: absolute; top: 0; right: 0;
  width: 18rpx; height: 18rpx; background: #f43f5e;
  border-radius: 50%; border: 4rpx solid #fff;
}
.nav-dot.shine { background: #3b82f6; animation: lg-pulse 2s infinite; }

/* Menu List */
.menu-area { padding: 8rpx 0; }
.menu-btn-card {
  display: flex; align-items: center; padding: 36rpx 48rpx;
  background: #ffffff;
  border-radius: 24rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 4rpx 16rpx rgba(0,0,0,0.04);
  transition: all 0.2s;
}
.menu-btn-card:active {
  transform: scale(0.98);
  background: #f8fafc;
}
.m-prefix { width: 64rpx; font-size: 34rpx; }
.m-label { flex: 1; font-size: 30rpx; font-weight: 700; color: #334155; }
.m-suffix { font-size: 32rpx; color: #cbd5e1; }

/* Logout */
.logout-sect { padding: 24rpx 0 64rpx; }
.logout-btn-red {
  width: 100%; height: 100rpx; border-radius: 100rpx !important;
  background: linear-gradient(135deg, #f43f5e, #e11d48);
  color: #ffffff;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 30rpx;
  box-shadow: 0 12rpx 32rpx rgba(244, 63, 94, 0.3);
  transition: all 0.3s;
}
.logout-btn-red:active {
  transform: scale(0.95);
  box-shadow: 0 6rpx 16rpx rgba(244, 63, 94, 0.4);
}

.version-info { text-align: center; padding-bottom: 48rpx; opacity: 0.5; }
.version-info text { font-size: 22rpx; color: #94a3b8; font-family: monospace; letter-spacing: 1rpx; }
.list-bottom-spacer { height: 140rpx; }
</style>
