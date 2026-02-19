<template>
  <view class="login-page">
    <!-- Background Gradient -->
    <view class="login-bg"></view>

    <!-- Status Bar Spacer -->
    <view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Header -->
    <view class="login-header fade-in">
      <view class="brand-icon">🚁</view>
      <text class="brand-title">低空冷链</text>
      <text class="brand-subtitle">冷链直达 · 新鲜到家</text>
    </view>

    <!-- Login Card -->
    <view class="login-card fade-in" style="animation-delay: 0.1s">
      <text class="card-title">手机号登录</text>

      <view class="input-group">
        <view class="input-item">
          <text class="input-icon">📱</text>
          <input
            v-model="phone"
            type="number"
            maxlength="11"
            placeholder="请输入手机号"
            class="input-field"
            @confirm="handleLogin"
          />
        </view>
        <view class="input-item">
          <text class="input-icon">🔒</text>
          <input
            v-model="password"
            :password="true"
            maxlength="32"
            placeholder="请输入密码"
            class="input-field"
            @confirm="handleLogin"
          />
        </view>
      </view>

      <button
        class="btn btn-primary btn-block login-btn"
        :class="{ 'btn-disabled': !canSubmit || submitting }"
        :loading="submitting"
        @tap="handleLogin"
      >
        登 录
      </button>

      <view class="login-footer">
        <text class="footer-text">还没有账号？</text>
        <text class="footer-link" @tap="goRegister">立即注册</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useUserStore } from '../../stores/user'

const userStore = useUserStore()
const phone = ref('')
const password = ref('')
const submitting = ref(false)
const statusBarHeight = ref(0)

const canSubmit = computed(() => phone.value.length >= 6 && password.value.length >= 6)

// Get status bar height
uni.getSystemInfo({
  success: (info) => {
    statusBarHeight.value = info.statusBarHeight || 44
  },
})

async function handleLogin() {
  if (!canSubmit.value || submitting.value) return
  submitting.value = true
  try {
    await userStore.login(phone.value, password.value)
    uni.showToast({ title: '登录成功', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 800)
  } catch {
    // error handled in request.ts
  } finally {
    submitting.value = false
  }
}

function goRegister() {
  uni.navigateTo({ url: '/pages/register/register' })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
}

.login-bg {
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 65vh;
  background: linear-gradient(160deg, #2C3E50 0%, #3D5166 40%, #5A7A99 100%);
  border-radius: 0 0 60rpx 60rpx;
}

.login-header {
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 100rpx;
  margin-bottom: 80rpx;
}

.brand-icon {
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.brand-title {
  font-size: 48rpx;
  font-weight: 700;
  color: #FFFFFF;
  letter-spacing: 4rpx;
}

.brand-subtitle {
  font-size: 26rpx;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 12rpx;
  letter-spacing: 2rpx;
}

.login-card {
  position: relative;
  z-index: 2;
  margin: 0 40rpx;
  padding: 60rpx 40rpx;
  background: #FFFFFF;
  border-radius: 24rpx;
  box-shadow: 0 8rpx 60rpx rgba(0, 0, 0, 0.1);
}

.card-title {
  display: block;
  font-size: 36rpx;
  font-weight: 700;
  color: var(--color-primary);
  margin-bottom: 48rpx;
  text-align: center;
}

.input-group {
  margin-bottom: 40rpx;
}

.input-item {
  display: flex;
  align-items: center;
  height: 96rpx;
  border-bottom: 2rpx solid var(--color-divider);
  margin-bottom: 8rpx;
}

.input-item:last-child {
  margin-bottom: 0;
}

.input-icon {
  font-size: 36rpx;
  margin-right: 20rpx;
  width: 44rpx;
  text-align: center;
}

.input-field {
  flex: 1;
  height: 96rpx;
  font-size: 30rpx;
  color: var(--color-text);
}

.login-btn {
  margin-top: 20rpx;
  height: 92rpx;
  font-size: 32rpx;
  letter-spacing: 8rpx;
}

.login-footer {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 40rpx;
}

.footer-text {
  font-size: 26rpx;
  color: var(--color-text-secondary);
}

.footer-link {
  font-size: 26rpx;
  color: var(--color-accent);
  font-weight: 600;
  margin-left: 8rpx;
}
</style>
