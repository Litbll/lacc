<template>
  <view class="container">
    <!-- Immersive Header -->
    <view class="user-hero" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="mesh-bg"></view>
      <view class="header-content">
        <view class="avatar-group" @click="checkLogin">
          <view class="avatar-ring">
            <view class="avatar glass-light">
              <text class="u-emoji">{{ userInfo ? '👨‍💻' : '👤' }}</text>
            </view>
          </view>
          <view class="user-meta">
            <text class="u-name">{{ userInfo ? userInfo.name : '点击登录/注册' }}</text>
            <view class="u-tag" v-if="userInfo">
              <text>LACC 会员</text>
            </view>
          </view>
        </view>
        <uni-icons type="gear" size="24" color="#fff" @click="handleLogout" v-if="userInfo"></uni-icons>
      </view>

      <!-- Stats Grid -->
      <view class="stats-row">
        <view class="stat-item">
          <text class="num">12</text>
          <text class="label">我的余额</text>
        </view>
        <view class="stat-item">
          <text class="num">8</text>
          <text class="label">优惠券</text>
        </view>
        <view class="stat-item">
          <text class="num">1250</text>
          <text class="label">积分</text>
        </view>
      </view>
    </view>

    <!-- Order Status Card -->
    <view class="main-body">
      <LaccCard :glass="true" margin="0 0 40rpx" padding="false" class="order-card">
        <view class="card-title">
          <text>我的订单</text>
          <view class="all">
            <text>查看全部</text>
            <uni-icons type="right" size="12" color="#94a3b8"></uni-icons>
          </view>
        </view>
        <view class="status-grid">
          <view class="status-item" v-for="s in orderStatus" :key="s.label">
            <view class="s-icon">
              <text class="s-emoji">{{ s.emoji }}</text>
              <view class="badge" v-if="s.count">{{ s.count }}</view>
            </view>
            <text class="s-label">{{ s.label }}</text>
          </view>
        </view>
      </LaccCard>

      <!-- VIP Banner -->
      <view class="vip-banner">
        <view class="vip-text">
          <text class="t1">LACC 尊享卡</text>
          <text class="t2">全年免无人机配送费 12 次</text>
        </view>
        <view class="vip-btn">立即续费</view>
      </view>

      <!-- Service Menu -->
      <view class="menu-list">
        <LaccCard 
          v-for="m in menus" 
          :key="m.label" 
          :glass="true" 
          :hover="true" 
          margin="0 0 24rpx"
          class="menu-item"
        >
          <view class="m-left">
            <view class="m-icon" :style="{ background: m.bg }">
              <uni-icons :type="m.icon" size="18" color="#fff"></uni-icons>
            </view>
            <text class="m-label">{{ m.label }}</text>
          </view>
          <uni-icons type="right" size="14" color="#cbd5e1"></uni-icons>
        </LaccCard>
      </view>
    </view>

    <view class="safe-area"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { onShow } from '@dcloudio/uni-app';
import LaccCard from '@/components/LaccCard.vue';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { logout } from '@/api/auth';
import type { User } from '@/api/auth';

const { statusBarHeight, safeAreaBottom } = useSystemInfo();
const userInfo = ref<User | null>(null);

const orderStatus = [
  { label: '待付款', emoji: '💳', count: 0 },
  { label: '待接单', emoji: '📢', count: 0 },
  { label: '配送中', emoji: '🛸', count: 0 },
  { label: '已完成', emoji: '✅', count: 0 },
  { label: '售后', emoji: '🛠️', count: 0 }
];

const menus = [
  { label: '收货地址管理', icon: 'location', bg: '#6366f1' },
  { label: '配送时段偏好', icon: 'calendar', bg: '#10b981' },
  { label: '冷链追踪历史', icon: 'map', bg: '#3b82f6' },
  { label: '无人机飞行规定', icon: 'paperplane', bg: '#f59e0b' },
  { label: '我的客服', icon: 'chat', bg: '#f43f5e' }
];

function checkLogin() {
  if (!userInfo.value) {
    uni.navigateTo({ url: '/pages/auth/login' });
  }
}

function handleLogout() {
  uni.showModal({
    title: '退出登录',
    content: '确定要退出当前账号吗？',
    success: (res) => {
      if (res.confirm) {
        logout();
        userInfo.value = null;
        uni.showToast({ title: '已退出', icon: 'none' });
      }
    }
  });
}

function refreshUserInfo() {
  const user = uni.getStorageSync('userInfo');
  if (user) {
    userInfo.value = user;
  } else {
    userInfo.value = null;
  }
}

onShow(() => {
  refreshUserInfo();
});

onMounted(() => {
  refreshUserInfo();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
}

.user-hero {
  height: 520rpx;
  background: linear-gradient(135deg, #1e1b4b, #312e81);
  position: relative;
  padding: 40rpx;
  color: #fff;
  overflow: hidden;

  .mesh-bg {
    position: absolute;
    inset: 0;
    background-image: radial-gradient(circle at 1px 1px, rgba(255,255,255,0.05) 1px, transparent 0);
    background-size: 20px 20px;
  }
}

.header-content {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 40rpx;
}

.avatar-group {
  display: flex;
  align-items: center;
  gap: 30rpx;
  
  .avatar-ring {
    padding: 6rpx;
    background: linear-gradient(to bottom, #6366f1, #818cf8);
    border-radius: 60rpx;
  }
  
  .avatar {
    width: 100rpx;
    height: 100rpx;
    border-radius: 50rpx;
    display: grid;
    place-items: center;
    .u-emoji { font-size: 50rpx; }
  }
  
  .u-name { font-size: 36rpx; font-weight: 800; display: block; }
  .u-tag {
    margin-top: 10rpx;
    display: inline-block;
    padding: 2rpx 16rpx;
    background: rgba(255,255,255,0.2);
    border-radius: 6rpx;
    font-size: 18rpx;
    font-weight: 700;
  }
}

.stats-row {
  position: relative;
  display: flex;
  justify-content: space-between;
  margin-top: 60rpx;
  padding: 0 40rpx;
  
  .stat-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8rpx;
    .num { font-size: 36rpx; font-weight: 900; }
    .label { font-size: 22rpx; opacity: 0.7; }
  }
}

.main-body {
  margin-top: -60rpx;
  padding: 0 30rpx 40rpx;
  position: relative;
  z-index: 10;
}

.order-card {
  background: rgba(255, 255, 255, 0.95);
  .card-title {
    padding: 30rpx 40rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 28rpx;
    font-weight: 800;
    color: #1e1b4b;
    border-bottom: 1px solid #f1f5f9;
    
    .all {
      display: flex;
      align-items: center;
      gap: 6rpx;
      font-size: 22rpx;
      color: #94a3b8;
      font-weight: 500;
    }
  }
}

.status-grid {
  display: flex;
  justify-content: space-between;
  padding: 40rpx;
  
  .status-item {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16rpx;
    
    .s-icon {
      position: relative;
      .s-emoji { font-size: 44rpx; }
      .badge {
        position: absolute;
        top: -10rpx;
        right: -10rpx;
        background: #f43f5e;
        color: #fff;
        font-size: 18rpx;
        min-width: 28rpx;
        height: 28rpx;
        border-radius: 14rpx;
        display: grid;
        place-items: center;
        border: 2rpx solid #fff;
      }
    }
    
    .s-label { font-size: 22rpx; color: #475569; font-weight: 600; }
  }
}

.vip-banner {
  height: 140rpx;
  background: linear-gradient(105deg, #1e1b4b, #4338ca);
  border-radius: 24rpx;
  margin-bottom: 40rpx;
  padding: 0 40rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #fff;
  box-shadow: 0 12rpx 30rpx rgba(30, 27, 75, 0.2);
  
  .t1 { font-size: 28rpx; font-weight: 800; display: block; }
  .t2 { font-size: 20rpx; opacity: 0.7; }
  
  .vip-btn {
    padding: 12rpx 32rpx;
    background: #eab308;
    color: #1e1b4b;
    border-radius: 99rpx;
    font-size: 22rpx;
    font-weight: 800;
  }
}

.menu-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  
  .m-left {
    display: flex;
    align-items: center;
    gap: 24rpx;
    
    .m-icon {
      width: 64rpx;
      height: 64rpx;
      border-radius: 18rpx;
      display: grid;
      place-items: center;
    }
    
    .m-label { font-size: 26rpx; font-weight: 700; color: #1e1b4b; }
  }
}

.safe-area { 
  height: 100rpx; 
  @include safe-bottom;
}
</style>
