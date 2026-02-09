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
            <uni-icons type="paperplane-filled" size="40" color="#6366f1"></uni-icons>
          </view>
          <text class="brand-name">LACC 低空冷链</text>
          <text class="brand-slogan">济南同城 · 极速直送 · 锁住鲜美</text>
        </view>

        <!-- Glass Login Card -->
        <view class="login-card glass shadow-lg">
          <view class="card-header">
            <text class="title">欢迎回来</text>
            <text class="subtitle">登录您的账号，开启鲜活体验</text>
          </view>

          <view class="form-area">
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
                placeholder="请输入密码" 
                placeholder-style="color: #94a3b8; font-size: 28rpx;"
                @focus="activeField = 'password'"
                @blur="activeField = ''"
              />
            </view>

            <view class="action-footer">
              <text class="forgot">忘记密码？</text>
            </view>

            <view class="submit-btn pressable" :class="{ disabled: !isValid || loading }" @click="handleLogin">
              <text v-if="!loading">登录账号</text>
              <view v-else class="loader"></view>
            </view>
          </view>

          <view class="register-prompt">
            <text>还没有账号？</text>
            <text class="link" @click="goToRegister">立即注册</text>
          </view>
        </view>

        <!-- Footer Policy -->
        <view class="policy-check">
          <uni-icons type="checkbox-filled" size="16" color="#6366f1"></uni-icons>
          <text>登录即代表您已阅读并同意 <text class="l-link">服务协议</text> 与 <text class="l-link">隐私政策</text></text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { login } from '@/api/auth';

const phone = ref('');
const password = ref('');
const loading = ref(false);
const activeField = ref('');

const isValid = computed(() => {
  return phone.value.length === 11 && password.value.length >= 6;
});

async function handleLogin() {
  if (!isValid.value || loading.value) return;

  loading.value = true;
  try {
    const res = await login({
      phone: phone.value,
      password: password.value,
    });

    uni.setStorageSync('token', res.token);
    uni.setStorageSync('userInfo', res.user);

    uni.showToast({ title: '登录成功', icon: 'success' });

    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' });
    }, 1000);
  } catch (error: any) {
    console.error('Login error:', error);
    uni.showToast({ title: error.message || '登录失败', icon: 'none' });
  } finally {
    loading.value = false;
  }
}

function goToRegister() {
  uni.navigateTo({ url: '/pages/auth/register' });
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
    opacity: 0.15;
    animation: move 20s infinite alternate;
  }
  .blob-1 { background: #6366f1; top: -100rpx; left: -100rpx; }
  .blob-2 { background: #10b981; bottom: -100rpx; right: -100rpx; animation-delay: -10s; }
  .blob-3 { background: #3b82f6; top: 50%; left: 50%; transform: translate(-50%, -50%); animation-delay: -5s; }
}

@keyframes move {
  from { transform: translate(0, 0) scale(1); }
  to { transform: translate(100rpx, 50rpx) scale(1.1); }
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
  max-width: 650rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.brand-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 60rpx; // Compressed
  
  .logo-ring {
    width: 120rpx;
    height: 120rpx;
    background: #fff;
    border-radius: 50%;
    display: grid;
    place-items: center;
    box-shadow: 0 20rpx 50rpx rgba(0,0,0,0.05);
    margin-bottom: 32rpx;
  }
  
  .brand-name { font-size: 44rpx; font-weight: 900; color: #1e1b4b; letter-spacing: 2rpx; }
  .brand-slogan { font-size: 22rpx; color: #94a3b8; font-weight: 700; margin-top: 10rpx; }
}

.login-card {
  width: 100%;
  padding: 56rpx 44rpx; // Reduced vertical padding
  border-radius: 60rpx;
  border: 1px solid rgba(255,255,255,0.4);
  background: rgba(255, 255, 255, 0.4);
  backdrop-filter: blur(20px);

  .card-header {
    margin-bottom: 48rpx;
    text-align: center;
    .title { font-size: 34rpx; font-weight: 900; color: #1e1b4b; display: block; }
    .subtitle { font-size: 22rpx; color: #64748b; font-weight: 600; margin-top: 10rpx; display: block; }
  }
}

.form-area {
  .input-item {
    height: 104rpx;
    margin-bottom: 24rpx;
    border-radius: 32rpx;
    padding: 0 32rpx;
    display: flex;
    align-items: center;
    gap: 20rpx;
    border: 3rpx solid transparent;
    transition: all 0.3s;
    background: rgba(255,255,255,0.5);
    
    &.focus { border-color: #6366f1; background: #fff; box-shadow: 0 10rpx 30rpx rgba(99, 102, 241, 0.05); }

    .input { flex: 1; height: 100%; font-size: 28rpx; color: #1e1b4b; font-weight: 700; }
  }
  
  .action-footer {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 48rpx;
    .forgot { font-size: 24rpx; color: #64748b; font-weight: 700; }
  }
}

.submit-btn {
  height: 104rpx;
  background: #1e1b4b;
  color: #fff;
  border-radius: 52rpx;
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

.register-prompt {
  margin-top: 48rpx;
  text-align: center;
  display: flex;
  justify-content: center;
  gap: 12rpx;
  text { font-size: 24rpx; color: #94a3b8; font-weight: 700; }
  .link { color: #6366f1; }
}

.policy-check {
  margin-top: 80rpx; // Reduced
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  text { font-size: 20rpx; color: #94a3b8; font-weight: 600; }
  .l-link { color: #64748b; font-weight: 800; border-bottom: 1px solid #cbd5e1; margin: 0 4rpx; }
}
</style>
