<template>
  <view class="login-page lg-page">
    <!-- 0. Dynamic Mesh Background -->
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>
    
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Header Section (Floating) -->
    <view class="brand-sect">
      <view class="logo-box-luxe lg-card">
        <text class="logo-emoji">🛸</text>
      </view>
      <text class="brand-name">低空冷链</text>
      <text class="brand-desc">智慧空域 · 极速直达</text>
    </view>

    <!-- Main Auth Card -->
    <view class="auth-card-vibrant lg-card-vibrant lg-card">
      <view class="card-title-row">
        <text class="c-title">欢迎登陆</text>
        <view class="c-dot"></view>
      </view>

      <view class="input-stack">
        <view class="input-wrap lg-input" :class="{ focus: focusField === 'phone' }">
          <text class="i-icon">📱</text>
          <input
            v-model="phone"
            type="number"
            maxlength="11"
            placeholder="手机号 / 账号"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'phone'"
            @blur="focusField = ''"
          />
        </view>

        <view class="input-wrap lg-input mt-md" :class="{ focus: focusField === 'password' }">
          <text class="i-icon">🔒</text>
          <input
            v-model="password"
            :password="true"
            maxlength="32"
            placeholder="请输入密码"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'password'"
            @blur="focusField = ''"
            @confirm="handleLogin"
          />
        </view>
      </view>

      <view class="action-row">
        <view 
          class="login-btn lg-btn lg-btn-primary" 
          :class="{ disabled: !canSubmit, loading: submitting }" 
          @tap="handleLogin"
        >
          <text v-if="!submitting">进入系统</text>
          <text v-else>正在校对...</text>
        </view>
      </view>

      <view class="auth-footer">
        <text class="f-text">初次使用该系统？</text>
        <text class="f-link" @tap="goRegister">点击注册</text>
      </view>
    </view>

    <view class="bottom-legal">
      <text>© 2026 低空冷链物流系统</text>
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
const statusBarHeight = ref(44)
const focusField = ref('')

const canSubmit = computed(() => phone.value.length >= 2 && password.value.length >= 6)

uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

async function handleLogin() {
  if (!canSubmit.value || submitting.value) return
  submitting.value = true
  try {
    await userStore.login(phone.value, password.value)
    uni.showToast({ title: '验证通过', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 800)
  } catch {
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
  padding: 0 48rpx;
}

.brand-sect {
  padding-top: 100rpx; text-align: center; margin-bottom: 80rpx; position: relative; z-index: 2;
}
.logo-box-luxe {
  width: 160rpx; height: 160rpx;
  margin: 0 auto 40rpx;
  display: flex; align-items: center; justify-content: center;
}
.logo-emoji { font-size: 80rpx; }
.brand-name { font-size: 52rpx; font-weight: 900; color: #1e293b; display: block; letter-spacing: 4rpx; }
.brand-desc { font-size: 26rpx; color: #64748b; margin-top: 12rpx; display: block; font-weight: 700; opacity: 0.8; }

/* Auth Card */
.auth-card-vibrant {
  padding: 64rpx 48rpx;
  position: relative; z-index: 2;
}

.card-title-row { display: flex; align-items: center; gap: 16rpx; margin-bottom: 60rpx; }
.c-title { font-size: 36rpx; font-weight: 900; color: #334155; }
.c-dot {
  width: 12rpx; height: 12rpx; background: #3b82f6; border-radius: 50%;
  box-shadow: 0 0 16rpx rgba(59, 130, 246, 0.6);
  animation: pulse-dot 2s ease-in-out infinite;
}
@keyframes pulse-dot {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.5); opacity: 1; }
}

.input-wrap {
  display: flex; align-items: center; height: 110rpx;
  padding: 0 32rpx;
}
.i-icon { font-size: 36rpx; margin-right: 24rpx; opacity: 0.7; }
.real-input { flex: 1; height: 100%; color: #1e293b; font-size: 32rpx; font-weight: 600; }
.p-class { color: #94a3b8; font-size: 30rpx; font-weight: 500; }

.action-row { margin-top: 64rpx; }
.login-btn {
  width: 100%;
}
.login-btn.disabled { opacity: 0.45; filter: grayscale(0.5); pointer-events: none; }
.login-btn.loading { opacity: 0.8; }

.auth-footer { display: flex; justify-content: center; align-items: center; gap: 12rpx; margin-top: 56rpx; }
.f-text { font-size: 28rpx; color: #64748b; font-weight: 600; }
.f-link {
  font-size: 28rpx; color: #3b82f6; font-weight: 900;
  transition: all 0.2s;
}
.f-link:active { transform: scale(0.95); opacity: 0.7; }

.bottom-legal {
  position: absolute; bottom: 80rpx; left: 0; right: 0; text-align: center; z-index: 2;
}
.bottom-legal text { font-size: 22rpx; color: #94a3b8; font-family: monospace; letter-spacing: 2rpx; font-weight: 700; opacity: 0.6; }

.mt-md { margin-top: 32rpx; }
</style>
