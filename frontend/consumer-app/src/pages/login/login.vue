<template>
  <view class="login-page">
    <!-- Cosmetic Soft Glows -->
    <view class="glow g1"></view>
    <view class="glow g2"></view>
    <view class="glow g3"></view>
    
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Header Section -->
    <view class="brand-sect">
      <view class="logo-box-glass">
        <text class="logo-emoji">🛸</text>
      </view>
      <text class="brand-name">低空冷链</text>
      <text class="brand-desc">智慧空域 · 极速直达</text>
    </view>

    <!-- Main Card -->
    <view class="auth-glass-card">
      <view class="card-title-row">
        <text class="c-title">欢迎登陆</text>
        <view class="c-dot"></view>
      </view>

      <view class="input-stack">
        <view class="glass-input-box" :class="{ focus: focusField === 'phone' }">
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

        <view class="glass-input-box mt-md" :class="{ focus: focusField === 'password' }">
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
          class="login-btn-prime" 
          :class="{ disabled: !canSubmit, loading: submitting }" 
          @tap="handleLogin"
        >
          <text v-if="!submitting">进入系统</text>
          <text v-else>正在校对...</text>
          <view class="btn-shimmer" v-if="!submitting"></view>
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

uni.getSystemInfo({ success: (i) => { statusBarHeight.value = i.statusBarHeight || 44 } })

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
  background: #f0f4f8;
  position: relative;
  overflow: hidden;
  padding: 0 48rpx;
}

/* Background Effects */
.glow { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.4; z-index: 1; }
.glow.g1 { width: 500rpx; height: 500rpx; top: -100rpx; right: -50rpx; background: #dbeafe; }
.glow.g2 { width: 400rpx; height: 400rpx; bottom: 5%; left: -100rpx; background: #e0f2fe; }
.glow.g3 { width: 300rpx; height: 300rpx; top: 30%; left: 40%; background: #f0f9ff; opacity: 0.2; }

.brand-sect {
  padding-top: 100rpx; text-align: center; margin-bottom: 80rpx; position: relative; z-index: 2;
}
.logo-box-glass {
  width: 160rpx; height: 160rpx; background: rgba(255,255,255,0.6);
  backdrop-filter: blur(20px); border-radius: 44rpx; margin: 0 auto 40rpx;
  display: flex; align-items: center; justify-content: center;
  border: 1px solid rgba(255,255,255,0.8);
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.03);
}
.logo-emoji { font-size: 80rpx; }
.brand-name { font-size: 48rpx; font-weight: 800; color: #1e293b; display: block; letter-spacing: 4rpx; }
.brand-desc { font-size: 26rpx; color: #64748b; margin-top: 12rpx; display: block; font-weight: 600; }

/* Auth Card */
.auth-glass-card {
  background: rgba(255,255,255,0.7);
  backdrop-filter: blur(30px);
  border-radius: 56rpx;
  border: 1px solid rgba(255,255,255,0.8);
  padding: 64rpx 48rpx;
  box-shadow: 0 40rpx 100rpx rgba(30, 41, 59, 0.08);
  position: relative; z-index: 2;
}

.card-title-row { display: flex; align-items: center; gap: 16rpx; margin-bottom: 60rpx; }
.c-title { font-size: 34rpx; font-weight: 800; color: #334155; }
.c-dot { width: 12rpx; height: 12rpx; background: #3b82f6; border-radius: 50%; box-shadow: 0 0 12rpx rgba(59, 130, 246, 0.5); }

.glass-input-box {
  display: flex; align-items: center; height: 110rpx;
  background: rgba(255,255,255,0.5); border-radius: 28rpx;
  border: 1px solid #f1f5f9; padding: 0 32rpx;
  transition: all 0.3s;
}
.glass-input-box.focus {
  background: #ffffff;
  border-color: #3b82f6;
  box-shadow: 0 10rpx 30rpx rgba(59, 130, 246, 0.05);
}

.i-icon { font-size: 36rpx; margin-right: 24rpx; opacity: 0.7; }
.real-input { flex: 1; height: 100%; color: #1e293b; font-size: 32rpx; font-weight: 600; }
.p-class { color: #94a3b8; font-size: 30rpx; font-weight: 500; }

.action-row { margin-top: 64rpx; }
.login-btn-prime {
  height: 110rpx; background: linear-gradient(135deg, #3b82f6, #2563eb);
  border-radius: 32rpx; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 34rpx; font-weight: 800;
  box-shadow: 0 20rpx 40rpx rgba(37, 99, 235, 0.2);
  position: relative; overflow: hidden;
}
.login-btn-prime.disabled { opacity: 0.5; filter: grayscale(1); pointer-events: none; }
.login-btn-prime.loading { opacity: 0.8; }

.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,0.2) 50%, transparent 65%);
  animation: shimmer 3s infinite linear;
}
@keyframes shimmer {
  0% { transform: translateX(-150%) skewX(-20deg); }
  100% { transform: translateX(150%) skewX(-20deg); }
}

.auth-footer { display: flex; justify-content: center; align-items: center; gap: 12rpx; margin-top: 56rpx; }
.f-text { font-size: 28rpx; color: #94a3b8; font-weight: 500; }
.f-link { font-size: 28rpx; color: #3b82f6; font-weight: 800; }

.bottom-legal {
  position: absolute; bottom: 80rpx; left: 0; right: 0; text-align: center; z-index: 2;
}
.bottom-legal text { font-size: 22rpx; color: #cbd5e1; font-family: monospace; letter-spacing: 2rpx; font-weight: 600; }

.mt-md { margin-top: 32rpx; }
</style>
