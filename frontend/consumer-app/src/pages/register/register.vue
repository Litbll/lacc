<template>
  <view class="register-page lg-page">
    <!-- 0. Dynamic Mesh Background -->
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>
    
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Header Section -->
    <view class="brand-sect">
      <view class="logo-box-luxe lg-card">
        <text class="logo-emoji">🚀</text>
      </view>
      <text class="brand-name">新会员注册</text>
      <text class="brand-desc">加入低空数字冷链，开启高效物流体验</text>
    </view>

    <!-- Main Auth Card -->
    <view class="auth-card-vibrant lg-card-vibrant lg-card">
      <view class="card-title-row">
        <text class="c-title">新用户注册</text>
        <view class="c-dot"></view>
      </view>

      <view class="input-stack">
        <view class="input-wrap lg-input" :class="{ focus: focusField === 'name' }">
          <text class="i-icon">👤</text>
          <input
            v-model="name"
            maxlength="20"
            placeholder="用户名 (2-20字)"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'name'"
            @blur="focusField = ''"
          />
        </view>

        <view class="input-wrap lg-input mt-24" :class="{ focus: focusField === 'phone' }">
          <text class="i-icon">📱</text>
          <input
            v-model="phone"
            type="number"
            maxlength="11"
            placeholder="绑定手机号"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'phone'"
            @blur="focusField = ''"
          />
        </view>

        <view class="input-wrap lg-input mt-24" :class="{ focus: focusField === 'password' }">
          <text class="i-icon">🔒</text>
          <input
            v-model="password"
            :password="true"
            maxlength="32"
            placeholder="请设置密码"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'password'"
            @blur="focusField = ''"
          />
        </view>

        <view class="input-wrap lg-input mt-24" :class="{ focus: focusField === 'confirm' }">
          <text class="i-icon">🔒</text>
          <input
            v-model="confirmPassword"
            :password="true"
            maxlength="32"
            placeholder="确认您的密码"
            placeholder-class="p-class"
            class="real-input"
            @focus="focusField = 'confirm'"
            @blur="focusField = ''"
            @confirm="handleRegister"
          />
        </view>
      </view>

      <view class="action-row">
        <view 
          class="login-btn lg-btn lg-btn-primary" 
          :class="{ disabled: !canSubmit, loading: submitting }" 
          @tap="handleRegister"
        >
          <text v-if="!submitting">完成注册</text>
          <text v-else>正在写入...</text>
        </view>
      </view>

      <view class="auth-footer">
        <text class="f-text">已经有账号了？</text>
        <text class="f-link" @tap="goLogin">点此登录</text>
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
const name = ref('')
const phone = ref('')
const password = ref('')
const confirmPassword = ref('')
const submitting = ref(false)
const statusBarHeight = ref(44)
const focusField = ref('')

uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })

const canSubmit = computed(() =>
  name.value.length >= 2 &&
  phone.value.length >= 2 &&
  password.value.length >= 6 &&
  confirmPassword.value === password.value
)

async function handleRegister() {
  if (!canSubmit.value || submitting.value) return
  if (password.value !== confirmPassword.value) {
    uni.showToast({ title: '两次输入的密码不一致', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    await userStore.register(name.value, phone.value, password.value)
    uni.showToast({ title: '注册成功', icon: 'success' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/index/index' })
    }, 800)
  } catch {
  } finally {
    submitting.value = false
  }
}

function goLogin() {
  uni.navigateBack()
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  padding: 0 48rpx 80rpx;
}

.brand-sect {
  padding-top: 60rpx; text-align: center; margin-bottom: 60rpx; position: relative; z-index: 2;
}
.logo-box-luxe {
  width: 140rpx; height: 140rpx;
  margin: 0 auto 30rpx;
  display: flex; align-items: center; justify-content: center;
}
.logo-emoji { font-size: 64rpx; }
.brand-name { font-size: 44rpx; font-weight: 900; color: #1e293b; display: block; letter-spacing: 2rpx; }
.brand-desc { font-size: 24rpx; color: #64748b; margin-top: 10rpx; display: block; font-weight: 700; opacity: 0.8; }

/* Auth Card */
.auth-card-vibrant {
  padding: 64rpx 48rpx;
  position: relative; z-index: 2;
}

.card-title-row { display: flex; align-items: center; gap: 16rpx; margin-bottom: 50rpx; }
.c-title { font-size: 34rpx; font-weight: 900; color: #334155; }
.c-dot {
  width: 12rpx; height: 12rpx; background: #2dd4bf; border-radius: 50%;
  box-shadow: 0 0 16rpx rgba(45, 212, 191, 0.6);
  animation: pulse-dot 2s ease-in-out infinite;
}
@keyframes pulse-dot {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.5); opacity: 1; }
}

.input-wrap {
  display: flex; align-items: center; height: 100rpx;
  padding: 0 28rpx;
}
.i-icon { font-size: 32rpx; margin-right: 20rpx; opacity: 0.7; }
.real-input { flex: 1; height: 100%; color: #1e293b; font-size: 30rpx; font-weight: 600; }
.p-class { color: #94a3b8; font-size: 28rpx; font-weight: 500; }

.action-row { margin-top: 64rpx; }
.login-btn {
  width: 100%;
}
.login-btn.disabled { opacity: 0.45; filter: grayscale(0.5); pointer-events: none; }

.auth-footer { display: flex; justify-content: center; align-items: center; gap: 12rpx; margin-top: 56rpx; }
.f-text { font-size: 28rpx; color: #64748b; font-weight: 600; }
.f-link {
  font-size: 28rpx; color: #2dd4bf; font-weight: 900;
  transition: all 0.2s;
}
.f-link:active { transform: scale(0.95); opacity: 0.7; }

.bottom-legal { text-align: center; margin-top: 60rpx; position: relative; z-index: 2; }
.bottom-legal text { font-size: 22rpx; color: #94a3b8; font-family: monospace; letter-spacing: 2rpx; font-weight: 700; opacity: 0.6; }

.mt-24 { margin-top: 24rpx; }
</style>
