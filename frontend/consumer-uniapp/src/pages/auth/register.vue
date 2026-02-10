<template>
  <view class="container fade-in">
    <!-- Animated Mesh Background -->
    <view class="bg-visual">
      <view class="blob blob-1"></view>
      <view class="blob blob-2"></view>
      <view class="blob blob-3"></view>
    </view>

    <view class="content-box">
      <view class="layout-wrapper">
        <!-- Brand Section -->
        <view class="brand-section">
          <view class="logo-ring">
            <uni-icons type="personadd-filled" size="36" color="#6366f1"></uni-icons>
          </view>
          <text class="brand-name">加入 LACC</text>
          <text class="brand-slogan">济南同城 · 专属低空鲜活专线</text>
        </view>

        <!-- Glass Register Card -->
        <view class="register-card glass shadow-lg">
          <view class="card-header">
            <text class="title">创建新账号</text>
            <text class="subtitle">仅需几步，开启您的极速鲜活之旅</text>
          </view>

          <view class="form-area">
            <view class="input-item glass-light" :class="{ focus: activeField === 'name' }">
              <uni-icons type="person-filled" size="18" :color="activeField === 'name' ? '#6366f1' : '#94a3b8'"></uni-icons>
              <input 
                class="input" 
                type="text" 
                v-model="name" 
                placeholder="请输入您的昵称" 
                placeholder-style="color: #94a3b8; font-size: 28rpx;"
                @focus="activeField = 'name'"
                @blur="activeField = ''"
              />
            </view>

            <view class="input-item glass-light" :class="{ focus: activeField === 'phone' }">
              <uni-icons type="phone-filled" size="18" :color="activeField === 'phone' ? '#6366f1' : '#94a3b8'"></uni-icons>
              <input 
                class="input" 
                type="number" 
                v-model="phone" 
                placeholder="请输入手机号" 
                placeholder-style="color: #94a3b8; font-size: 28rpx;"
                maxlength="11"
                @focus="activeField = 'phone'"
                @blur="activeField = ''"
              />
            </view>

            <view class="input-item glass-light" :class="{ focus: activeField === 'password' }">
              <uni-icons type="locked-filled" size="18" :color="activeField === 'password' ? '#6366f1' : '#94a3b8'"></uni-icons>
              <input 
                class="input" 
                type="password" 
                v-model="password" 
                placeholder="请设置登录密码" 
                placeholder-style="color: #94a3b8; font-size: 28rpx;"
                @focus="activeField = 'password'"
                @blur="activeField = ''"
              />
            </view>

            <view class="input-item glass-light" :class="{ focus: activeField === 'confirm' }">
              <uni-icons type="checkbox-filled" size="18" :color="activeField === 'confirm' ? '#6366f1' : '#94a3b8'"></uni-icons>
              <input 
                class="input" 
                type="password" 
                v-model="confirmPassword" 
                placeholder="请确认登录密码" 
                placeholder-style="color: #94a3b8; font-size: 28rpx;"
                @focus="activeField = 'confirm'"
                @blur="activeField = ''"
              />
            </view>

            <view class="submit-btn pressable" :class="{ disabled: !isValid || loading }" @click="handleRegister">
              <text v-if="!loading">立即开启</text>
              <view v-else class="loader"></view>
            </view>
          </view>

          <view class="login-prompt">
            <text>已有账号？</text>
            <text class="link" @click="goToLogin">返回登录</text>
          </view>
        </view>

        <!-- Footer Policy -->
        <view class="policy-check">
          <uni-icons type="info-filled" size="14" color="#94a3b8"></uni-icons>
          <text>注册即代表同意 <text class="l-link">济南低空物流服务条款</text></text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { register } from '@/api/auth';

const name = ref('');
const phone = ref('');
const password = ref('');
const confirmPassword = ref('');
const loading = ref(false);
const activeField = ref('');

const isValid = computed(() => {
  return (
    name.value.length >= 2 &&
    phone.value.length === 11 &&
    password.value.length >= 6 &&
    password.value === confirmPassword.value
  );
});

async function handleRegister() {
  if (!isValid.value || loading.value) return;

  loading.value = true;
  try {
    const res = await register({
      name: name.value,
      phone: phone.value,
      password: password.value,
    });

    if (res?.token) {
      uni.setStorageSync('token', res.token);
    }
    if (res?.user) {
      uni.setStorageSync('userInfo', res.user);
    }

    uni.showToast({ title: '欢迎加入 LACC', icon: 'success' });

    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' });
    }, 1200);
  } catch (error: any) {
    console.error('Register error:', error);
    const msg = error?.message ? String(error.message) : '注册失败';
    uni.showToast({ title: msg, icon: 'none' });
    if (msg.includes('已注册')) {
      uni.showModal({
        title: '手机号已注册',
        content: '该手机号已注册，是否直接去登录？',
        confirmText: '去登录',
        cancelText: '取消',
        success: (res) => {
          if (res.confirm) uni.redirectTo({ url: '/pages/auth/login' });
        },
      });
    }
  } finally {
    loading.value = false;
  }
}

function goToLogin() {
  uni.redirectTo({ url: '/pages/auth/login' });
}
</script>

<style lang="scss" scoped>
.container {
  height: 100vh;
  width: 100vw;
  position: relative;
  background-color: #f8fafc;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.bg-visual {
  position: absolute;
  inset: 0;
  z-index: 0;
  .blob {
    position: absolute;
    width: 600rpx;
    height: 600rpx;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.12;
    animation: move 20s infinite alternate;
  }
  .blob-1 { background: #6366f1; top: -100rpx; right: -100rpx; }
  .blob-2 { background: #10b981; bottom: -100rpx; left: -100rpx; animation-delay: -10s; }
  .blob-3 { background: #3b82f6; top: 10%; left: 30%; animation-delay: -5s; }
}

@keyframes move {
  from { transform: translate(0, 0) rotate(0deg); }
  to { transform: translate(120rpx, 80rpx) rotate(15deg); }
}

.content-box {
  position: relative;
  z-index: 10;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center; // Vertical center
  align-items: center; // Horizontal center
  padding: 0 60rpx;
}

.layout-wrapper {
  width: 100%;
  max-width: 650rpx; // Keep it compact and centered
  display: flex;
  flex-direction: column;
  align-items: center;
}

.brand-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 40rpx; // Compressed from 80rpx
  
  .logo-ring {
    width: 100rpx; // Reduced from 120rpx
    height: 100rpx;
    background: #fff;
    border-radius: 36rpx;
    display: grid;
    place-items: center;
    box-shadow: 0 20rpx 50rpx rgba(0,0,0,0.05);
    margin-bottom: 24rpx;
    transform: rotate(-5deg);
  }
  
  .brand-name { font-size: 40rpx; font-weight: 900; color: #1e1b4b; letter-spacing: 2rpx; }
  .brand-slogan { font-size: 20rpx; color: #94a3b8; font-weight: 700; margin-top: 8rpx; }
}

.register-card {
  width: 100%;
  padding: 48rpx 40rpx; // Reduced padding
  border-radius: 56rpx;
  border: 1px solid rgba(255,255,255,0.4);
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);

  .card-header {
    margin-bottom: 40rpx;
    text-align: center;
    .title { font-size: 34rpx; font-weight: 900; color: #1e1b4b; display: block; }
    .subtitle { font-size: 22rpx; color: #64748b; font-weight: 600; margin-top: 8rpx; display: block; }
  }
}

.form-area {
  .input-item {
    height: 96rpx; // Slightly compressed
    margin-bottom: 20rpx;
    border-radius: 28rpx;
    padding: 0 28rpx;
    display: flex;
    align-items: center;
    gap: 16rpx;
    border: 3rpx solid transparent;
    transition: all 0.3s;
    background: rgba(255,255,255,0.6);
    
    &.focus { border-color: #6366f1; background: #fff; box-shadow: 0 10rpx 30rpx rgba(99, 102, 241, 0.05); }

    .input { flex: 1; height: 100%; font-size: 28rpx; color: #1e1b4b; font-weight: 700; }
  }
}

.submit-btn {
  margin-top: 32rpx;
  height: 96rpx;
  background: #1e1b4b;
  color: #fff;
  border-radius: 48rpx;
  display: grid;
  place-items: center;
  font-size: 28rpx;
  font-weight: 900;
  letter-spacing: 4rpx;
  box-shadow: 0 20rpx 40rpx rgba(30, 27, 75, 0.2);
  transition: all 0.3s;
  
  &.disabled { background: #cbd5e1; box-shadow: none; }
  &:active { transform: scale(0.97); }

  .loader {
    width: 36rpx;
    height: 36rpx;
    border: 4rpx solid #fff;
    border-top-color: transparent;
    border-radius: 50%;
    animation: spin 1s linear infinite;
  }
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.login-prompt {
  margin-top: 40rpx;
  text-align: center;
  display: flex;
  justify-content: center;
  gap: 12rpx;
  text { font-size: 24rpx; color: #94a3b8; font-weight: 700; }
  .link { color: #6366f1; }
}

.policy-check {
  margin-top: 60rpx; // Reduced from 80rpx
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  text { font-size: 20rpx; color: #94a3b8; font-weight: 600; }
  .l-link { color: #64748b; font-weight: 800; border-bottom: 1px solid #cbd5e1; }
}
</style>
