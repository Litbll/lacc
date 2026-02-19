<template>
  <view class="user-page">
    <scroll-view scroll-y class="page-scroll">
      <!-- ===== Header Block (scrollable, not fixed) ===== -->
      <view class="header-block" :style="{ paddingTop: (statusBarHeight + 10) + 'px' }">
        <!-- Decorative shapes -->
        <view class="deco d1"></view>
        <view class="deco d2"></view>

        <!-- Profile Row -->
        <view class="profile-row">
          <view class="avatar-wrap">
            <view class="avatar">
              <text class="avatar-letter" v-if="userStore.isLoggedIn">{{ avatarLetter }}</text>
              <text class="avatar-letter" v-else>?</text>
            </view>
            <view class="level-badge" v-if="userStore.isLoggedIn" :class="memberLevel.style">
              <text class="level-icon">{{ memberLevel.icon }}</text>
            </view>
          </view>
          <view class="profile-info" v-if="userStore.isLoggedIn">
            <view class="name-line">
              <text class="nick">{{ userStore.userInfo?.name || '用户' }}</text>
              <view class="member-pill" :class="memberLevel.style">
                <text>{{ memberLevel.label }}</text>
              </view>
            </view>
            <text class="phone">{{ maskedPhone }}</text>
            <text class="greeting">{{ greetingText }}，欢迎回来 👋</text>
          </view>
          <view class="profile-info" v-else @tap="goLogin">
            <text class="nick">点击登录</text>
            <text class="phone">体验更多功能</text>
          </view>
        </view>

        <!-- Stats Row inside header -->
        <view class="stats-row" v-if="userStore.isLoggedIn">
          <view class="stat-box" @tap="goOrders('')">
            <text class="stat-num">{{ summary.total_orders || 0 }}</text>
            <text class="stat-txt">订单</text>
          </view>
          <view class="stat-box" @tap="goCoupons">
            <text class="stat-num">{{ summary.coupons || 0 }}</text>
            <text class="stat-txt">优惠券</text>
          </view>
          <view class="stat-box" @tap="goMember">
            <text class="stat-num">{{ summary.points || 0 }}</text>
            <text class="stat-txt">积分</text>
          </view>
          <view class="stat-box">
            <text class="stat-num">¥{{ summary.balance || '0.00' }}</text>
            <text class="stat-txt">余额</text>
          </view>
        </view>
      </view>

      <!-- ===== Content Cards ===== -->
      <view class="card-area">
        <!-- Order Card -->
        <view class="card order-card">
          <view class="card-head">
            <view class="card-dot"></view>
            <text class="card-label">我的订单</text>
            <text class="card-link" @tap="goOrders('')">全部订单 ›</text>
          </view>
          <view class="order-row">
            <view class="o-item" @tap="goOrders('pending_payment')">
              <view class="o-icon bg-orange"><text>💰</text></view>
              <text class="o-txt">待付款</text>
              <view class="o-badge" v-if="summary.pending_payment">
                <text>{{ summary.pending_payment }}</text>
              </view>
            </view>
            <view class="o-item" @tap="goOrders('pending_shipment')">
              <view class="o-icon bg-blue"><text>📦</text></view>
              <text class="o-txt">待发货</text>
              <view class="o-badge" v-if="summary.pending_shipment">
                <text>{{ summary.pending_shipment }}</text>
              </view>
            </view>
            <view class="o-item" @tap="goOrders('in_delivery')">
              <view class="o-icon bg-green"><text>🚁</text></view>
              <text class="o-txt">配送中</text>
              <view class="o-badge" v-if="summary.in_delivery">
                <text>{{ summary.in_delivery }}</text>
              </view>
            </view>
            <view class="o-item" @tap="goOrders('completed')">
              <view class="o-icon bg-purple"><text>✅</text></view>
              <text class="o-txt">已完成</text>
            </view>
          </view>
        </view>

        <!-- Menu Card -->
        <view class="card menu-card">
          <view class="m-row" @tap="goAddress">
            <view class="m-icon-wrap mi-red"><text class="m-icon">📍</text></view>
            <text class="m-text">收货地址</text>
            <text class="m-arrow">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="m-row" @tap="goCoupons">
            <view class="m-icon-wrap mi-yellow"><text class="m-icon">🎫</text></view>
            <text class="m-text">优惠券</text>
            <text class="m-arrow">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="m-row" @tap="goMember">
            <view class="m-icon-wrap mi-gold"><text class="m-icon">👑</text></view>
            <text class="m-text">会员中心</text>
            <text class="m-arrow">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="m-row">
            <view class="m-icon-wrap mi-blue"><text class="m-icon">❓</text></view>
            <text class="m-text">帮助与反馈</text>
            <text class="m-arrow">›</text>
          </view>
          <view class="m-divider"></view>
          <view class="m-row">
            <view class="m-icon-wrap mi-gray"><text class="m-icon">📄</text></view>
            <text class="m-text">关于我们</text>
            <text class="m-arrow">›</text>
          </view>
        </view>

        <!-- Logout -->
        <view class="logout-area" v-if="userStore.isLoggedIn">
          <view class="logout-btn" @tap="handleLogout">
            <text class="logout-txt">退出登录</text>
          </view>
        </view>

        <view style="height: 140rpx;"></view>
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

const maskedPhone = computed(() => {
  const p = userStore.userInfo?.phone || ''
  if (p.length >= 7) return p.slice(0, 3) + '****' + p.slice(-4)
  return p
})

const greetingText = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const memberLevel = computed(() => {
  const p = summary.value.points || 0
  if (p >= 10000) return { label: '钻石会员', style: 'lvl-diamond', icon: '💎' }
  if (p >= 5000) return { label: '黄金会员', style: 'lvl-gold', icon: '🥇' }
  if (p >= 1000) return { label: '白银会员', style: 'lvl-silver', icon: '🥈' }
  return { label: '青铜会员', style: 'lvl-bronze', icon: '🥉' }
})

async function loadSummary() {
  if (!userStore.isLoggedIn) return
  try {
    await userStore.fetchUserInfo()
    await userStore.fetchSummary()
    summary.value = userStore.summary || {}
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
    title: '提示', content: '确定要退出登录吗？', confirmColor: '#E53935',
    success: (r: any) => {
      if (r.confirm) {
        userStore.logout()
        summary.value = {}
        uni.showToast({ title: '已退出登录', icon: 'none' })
      }
    },
  })
}

onShow(loadSummary)
</script>

<style scoped>
.user-page { min-height: 100vh; background: #F0F2F7; }
.page-scroll { height: 100vh; }

/* ====== Header ====== */
.header-block {
  position: relative;
  background: linear-gradient(160deg, #1A2A3A 0%, #2C3E50 60%, #3D566E 100%);
  padding-bottom: 48rpx;
  overflow: hidden;
}
/* Decorative shapes for depth */
.deco { position: absolute; border-radius: 50%; }
.deco.d1 {
  width: 300rpx; height: 300rpx;
  top: -80rpx; right: -60rpx;
  background: radial-gradient(circle, rgba(200,161,101,0.08) 0%, transparent 70%);
}
.deco.d2 {
  width: 180rpx; height: 180rpx;
  bottom: 20rpx; left: -40rpx;
  background: radial-gradient(circle, rgba(255,255,255,0.04) 0%, transparent 70%);
}

/* Profile */
.profile-row {
  display: flex;
  align-items: center;
  padding: 28rpx 36rpx 0;
  position: relative;
  z-index: 2;
}
.avatar-wrap {
  position: relative;
  margin-right: 24rpx;
  flex-shrink: 0;
}
.avatar {
  width: 108rpx; height: 108rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #C8A165, #D4B882);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4rpx 20rpx rgba(200,161,101,0.35);
  border: 4rpx solid rgba(255,255,255,0.15);
}
.avatar-letter {
  font-size: 42rpx;
  font-weight: 800;
  color: #FFF;
}
.level-badge {
  position: absolute;
  bottom: -2rpx; right: -2rpx;
  width: 34rpx; height: 34rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3rpx solid #2C3E50;
}
.level-badge.lvl-bronze { background: linear-gradient(135deg, #D7A576, #A67C52); box-shadow: 0 2rpx 8rpx rgba(166,124,82,0.5); }
.level-badge.lvl-silver { background: linear-gradient(135deg, #E0E0E0, #BDBDBD); box-shadow: 0 2rpx 8rpx rgba(189,189,189,0.5); }
.level-badge.lvl-gold   { background: linear-gradient(135deg, #FFD54F, #F9A825); box-shadow: 0 2rpx 8rpx rgba(249,168,37,0.5); }
.level-badge.lvl-diamond{ background: linear-gradient(135deg, #81D4FA, #29B6F6); box-shadow: 0 2rpx 8rpx rgba(41,182,246,0.5); }
.level-icon { font-size: 16rpx; }

.profile-info { flex: 1; }
.name-line {
  display: flex;
  align-items: center;
}
.nick {
  font-size: 36rpx;
  font-weight: 700;
  color: #FFF;
  letter-spacing: 1rpx;
}
.member-pill {
  margin-left: 14rpx;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
  border: 1rpx solid rgba(255,255,255,0.2);
}
.member-pill.lvl-bronze { background: linear-gradient(135deg, rgba(215,165,118,0.25), rgba(166,124,82,0.1)); border-color: rgba(215,165,118,0.4); }
.member-pill.lvl-silver { background: linear-gradient(135deg, rgba(224,224,224,0.25), rgba(189,189,189,0.1)); border-color: rgba(224,224,224,0.4); }
.member-pill.lvl-gold   { background: linear-gradient(135deg, rgba(255,213,79,0.25), rgba(249,168,37,0.1)); border-color: rgba(255,213,79,0.4); }
.member-pill.lvl-diamond{ background: linear-gradient(135deg, rgba(129,212,250,0.25), rgba(41,182,246,0.1)); border-color: rgba(129,212,250,0.4); }

.member-pill text {
  font-size: 18rpx;
  font-weight: 600;
  letter-spacing: 1rpx;
}
.lvl-bronze text { color: #E8Ceb5; }
.lvl-silver text { color: #F5F5F5; }
.lvl-gold   text { color: #FFECB3; }
.lvl-diamond text{ color: #E1F5FE; }
.phone {
  font-size: 24rpx;
  color: rgba(255,255,255,0.5);
  margin-top: 6rpx;
  display: block;
}
.greeting {
  font-size: 22rpx;
  color: rgba(255,255,255,0.35);
  margin-top: 4rpx;
  display: block;
}

/* Stats Row */
.stats-row {
  display: flex;
  margin: 28rpx 36rpx 0;
  padding: 24rpx 0 4rpx;
  border-top: 1rpx solid rgba(255,255,255,0.07);
  position: relative;
  z-index: 2;
}
.stat-box {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.stat-num {
  font-size: 30rpx;
  font-weight: 700;
  color: #FFFFFF;
}
.stat-txt {
  font-size: 20rpx;
  color: rgba(255,255,255,0.4);
  margin-top: 6rpx;
}

/* ====== Card Area ====== */
.card-area {
  margin-top: -24rpx;
  position: relative;
  z-index: 5;
  border-radius: 36rpx 36rpx 0 0;
  background: #F0F2F7;
  padding-top: 28rpx;
}

/* Card base */
.card {
  margin: 0 24rpx 20rpx;
  background: #FFFFFF;
  border-radius: 24rpx;
  box-shadow: 0 4rpx 24rpx rgba(0,0,0,0.04);
}

/* ====== Order Card ====== */
.order-card { padding: 28rpx 24rpx 24rpx; }
.card-head {
  display: flex;
  align-items: center;
  margin-bottom: 24rpx;
}
.card-dot {
  width: 8rpx; height: 28rpx;
  border-radius: 4rpx;
  background: linear-gradient(180deg, #C8A165, #A67A42);
  margin-right: 12rpx;
}
.card-label {
  font-size: 30rpx;
  font-weight: 700;
  color: #222;
  flex: 1;
}
.card-link {
  font-size: 24rpx;
  color: #AAA;
}
.order-row {
  display: flex;
  justify-content: space-around;
}
.o-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  min-width: 110rpx;
}
.o-icon {
  width: 84rpx; height: 84rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 10rpx;
}
.o-icon text { font-size: 34rpx; }
.bg-orange { background: linear-gradient(135deg, #FFF3E0, #FFE0B2); }
.bg-blue   { background: linear-gradient(135deg, #E3F2FD, #BBDEFB); }
.bg-green  { background: linear-gradient(135deg, #E8F5E9, #C8E6C9); }
.bg-purple { background: linear-gradient(135deg, #F3E5F5, #E1BEE7); }
.o-txt {
  font-size: 22rpx;
  color: #666;
  font-weight: 500;
}
.o-badge {
  position: absolute;
  top: -4rpx; right: 6rpx;
  min-width: 30rpx; height: 30rpx;
  line-height: 30rpx;
  padding: 0 8rpx;
  border-radius: 30rpx;
  background: #FF4444;
  text-align: center;
}
.o-badge text {
  font-size: 18rpx;
  color: #FFF;
  font-weight: 600;
}

/* ====== Menu Card ====== */
.menu-card { padding: 8rpx 0; }
.m-row {
  display: flex;
  align-items: center;
  padding: 26rpx 28rpx;
}
.m-icon-wrap {
  width: 56rpx; height: 56rpx;
  border-radius: 14rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20rpx;
}
.mi-red    { background: linear-gradient(135deg, #FFEBEE, #FFCDD2); }
.mi-yellow { background: linear-gradient(135deg, #FFF8E1, #FFECB3); }
.mi-gold   { background: linear-gradient(135deg, #FFF3E0, #FFE0B2); }
.mi-blue   { background: linear-gradient(135deg, #E3F2FD, #BBDEFB); }
.mi-gray   { background: linear-gradient(135deg, #F5F5F5, #EEEEEE); }
.m-icon { font-size: 28rpx; }
.m-text {
  flex: 1;
  font-size: 28rpx;
  color: #333;
  font-weight: 500;
}
.m-arrow {
  font-size: 30rpx;
  color: #CCC;
}
.m-divider {
  height: 1rpx;
  background: #F5F5F5;
  margin: 0 28rpx;
}

/* ====== Logout ====== */
.logout-area { padding: 20rpx 24rpx; }
.logout-btn {
  height: 88rpx;
  border-radius: 44rpx;
  background: #FFF;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid #FFCDD2;
  box-shadow: 0 2rpx 12rpx rgba(229,57,53,0.06);
}
.logout-txt {
  font-size: 28rpx;
  font-weight: 600;
  color: #E53935;
  letter-spacing: 4rpx;
}
</style>
