<template>
  <view class="user-page">
    <scroll-view scroll-y class="page-scroll" show-scrollbar="false">
      <!-- ===== Header Block (Immersive Glassmorphism) ===== -->
      <view class="header-block" :style="{ paddingTop: (statusBarHeight + 20) + 'px' }">
        <!-- Abstract Glow Elements -->
        <view class="glow g1"></view>
        <view class="glow g2"></view>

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
              <view class="tier-pill" :class="memberLevel.style">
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
        <view class="glass-card section-card">
          <view class="section-head">
            <view class="h-left">
              <text class="h-title">配送动态</text>
              <text class="h-dot"></text>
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

        <!-- Service Menu Card -->
        <view class="glass-card section-card menu-card">
          <view class="menu-item" @tap="goAddress">
            <view class="m-prefix"><text>📍</text></view>
            <text class="m-label">收货地址管理</text>
            <text class="m-suffix">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="menu-item" @tap="goCoupons">
            <view class="m-prefix"><text>🎫</text></view>
            <text class="m-label">领券中心</text>
            <text class="m-suffix">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="menu-item" @tap="goMember">
            <view class="m-prefix"><text>💎</text></view>
            <text class="m-label">超级会员权益</text>
            <text class="m-suffix">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="menu-item">
            <view class="m-prefix"><text>💬</text></view>
            <text class="m-label">在线智能客服</text>
            <text class="m-suffix">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="menu-item">
            <view class="m-prefix"><text>🛠️</text></view>
            <text class="m-label">通用系统设置</text>
            <text class="m-suffix">›</text>
          </view>
        </view>

        <!-- Logout with Glass Effect -->
        <view class="logout-sect" v-if="userStore.isLoggedIn">
          <view class="logout-btn-glass" @tap="handleLogout">
            <text>退出登录</text>
          </view>
        </view>

        <view class="version-info">
          <text>Version 2.4.0 (Aero-Cold-Chain)</text>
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
  if (h < 6) return '凌晨好'
  if (h < 12) return '晨间好'
  if (h < 14) return '午间好'
  if (h < 18) return '午后好'
  return '晚间好'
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
  background: #f1f5f9;
}
.page-scroll { height: 100vh; }

/* ====== Header Block ====== */
.header-block {
  position: relative;
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  padding-bottom: 80rpx;
  overflow: hidden;
}
.glow { position: absolute; border-radius: 50%; opacity: 0.15; filter: blur(40px); }
.glow.g1 { width: 400rpx; height: 400rpx; top: -100rpx; right: -100rpx; background: #3b82f6; }
.glow.g2 { width: 300rpx; height: 300rpx; bottom: 0; left: -50rpx; background: #6366f1; }

.profile-row {
  display: flex; align-items: center;
  padding: 40rpx 40rpx 0;
  position: relative; z-index: 10;
}

.avatar-wrap { position: relative; margin-right: 32rpx; }
.avatar-glass {
  width: 128rpx; height: 128rpx;
  background: rgba(255,255,255,0.1);
  padding: 8rpx; border-radius: 50%;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255,255,255,0.15);
}
.avatar-inner {
  width: 100%; height: 100%;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 10rpx 20rpx rgba(37, 99, 235, 0.3);
}
.avatar-letter { color: #fff; font-size: 48rpx; font-weight: 800; }

.level-indicator {
  position: absolute; bottom: 0; right: 0;
  width: 44rpx; height: 44rpx; background: #fff;
  border-radius: 50%; display: flex; align-items: center; justify-content: center;
  font-size: 22rpx; border: 4rpx solid #0f172a;
}

.profile-content { flex: 1; }
.name-box { display: flex; align-items: center; gap: 16rpx; }
.user-nickname { font-size: 40rpx; font-weight: 800; color: #fff; letter-spacing: 1rpx; }
.tier-pill {
  padding: 4rpx 16rpx; border-radius: 20rpx;
  background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.1);
}
.tier-pill text { font-size: 18rpx; font-weight: 700; color: #3b82f6; }

.user-id { font-size: 22rpx; color: rgba(255,255,255,0.4); margin-top: 8rpx; display: block; font-family: monospace; }
.time-greeting { font-size: 24rpx; color: rgba(255,255,255,0.3); margin-top: 4rpx; display: block; }

/* Stats Plate */
.stats-plate-glass {
  margin: 48rpx 32rpx 0;
  background: rgba(255,255,255,0.06);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 32rpx;
  display: flex; align-items: center; padding: 32rpx 0;
  position: relative; z-index: 10;
}
.stat-unit { flex: 1; display: flex; flex-direction: column; align-items: center; }
.stat-unit .val { font-size: 32rpx; font-weight: 800; color: #fff; }
.stat-unit .lab { font-size: 20rpx; color: rgba(255,255,255,0.4); margin-top: 6rpx; font-weight: 600; }
.v-line { width: 1px; height: 40rpx; background: rgba(255,255,255,0.1); }

/* ====== Cards Area ====== */
.cards-area {
  margin-top: -32rpx;
  background: #f1f5f9;
  border-radius: 40rpx 40rpx 0 0;
  padding: 40rpx 24rpx;
  position: relative; z-index: 15;
}

.glass-card {
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(20px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.02);
}

.section-head {
  display: flex; justify-content: space-between; align-items: center; margin-bottom: 40rpx;
}
.h-left { display: flex; align-items: center; gap: 12rpx; }
.h-title { font-size: 30rpx; font-weight: 800; color: #1e293b; }
.h-dot { width: 10rpx; height: 10rpx; border-radius: 50%; background: #3b82f6; }
.h-link { font-size: 24rpx; color: #94a3b8; font-weight: 600; }

.order-nav { display: flex; justify-content: space-between; }
.nav-item { display: flex; flex-direction: column; align-items: center; gap: 12rpx; position: relative; }
.nav-icon {
  width: 90rpx; height: 90rpx; background: #f8fafc;
  display: flex; align-items: center; justify-content: center;
  border-radius: 24rpx; font-size: 36rpx; border: 1px solid #f1f5f9;
}
.nav-icon.active-drone { background: #eff6ff; border-color: #dbeafe; }
.nav-lab { font-size: 22rpx; font-weight: 700; color: #64748b; }
.nav-dot {
  position: absolute; top: 0; right: 0;
  width: 16rpx; height: 16rpx; background: #f43f5e;
  border-radius: 50%; border: 4rpx solid #fff;
}
.nav-dot.shine { background: #3b82f6; animation: pulse 2s infinite; }
@keyframes pulse {
  0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
  70% { transform: scale(1.1); box-shadow: 0 0 0 10rpx rgba(59, 130, 246, 0); }
  100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
}

/* Menu List */
.menu-card { padding: 8rpx 0; }
.menu-item { display: flex; align-items: center; padding: 32rpx 40rpx; }
.m-prefix { width: 60rpx; font-size: 32rpx; }
.m-label { flex: 1; font-size: 28rpx; font-weight: 700; color: #334155; }
.m-suffix { font-size: 32rpx; color: #cbd5e1; font-weight: 400; }
.m-divider { height: 1px; background: rgba(0,0,0,0.02); margin: 0 40rpx; }

/* Logout */
.logout-sect { padding: 20rpx 0 60rpx; }
.logout-btn-glass {
  height: 100rpx; background: rgba(244, 63, 94, 0.05);
  border: 1px solid rgba(244, 63, 94, 0.1);
  border-radius: 50rpx; display: flex; align-items: center; justify-content: center;
  color: #f43f5e; font-size: 28rpx; font-weight: 800; letter-spacing: 4rpx;
}
.logout-btn-glass:active { background: rgba(244, 63, 94, 0.1); transform: scale(0.98); }

.version-info { text-align: center; padding-bottom: 40rpx; }
.version-info text { font-size: 20rpx; color: #cbd5e1; font-family: monospace; letter-spacing: 1rpx; }

.list-bottom-spacer { height: 140rpx; }
</style>
