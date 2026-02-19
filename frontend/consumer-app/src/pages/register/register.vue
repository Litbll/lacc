<template>
  <view class="register-page">
    <view class="glow g1"></view>
    <view class="glow g2"></view>
    <view class="glow g3"></view>
    
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <view class="brand-sect">
      <view class="logo-box-glass">
        <text class="logo-emoji">🚀</text>
      </view>
      <text class="brand-name">新会员注册</text>
      <text class="brand-desc">加入低空数字冷链，开启高效物流体验</text>
    </view>

    <view class="auth-glass-card">
      <view class="card-title-row">
        <text class="c-title">新用户注册</text>
        <view class="c-dot"></view>
      </view>

      <view class="input-stack">
        <view class="glass-input-box" :class="{ focus: focusField === 'name' }">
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

        <view class="glass-input-box mt-24" :class="{ focus: focusField === 'phone' }">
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

        <view class="glass-input-box mt-24" :class="{ focus: focusField === 'password' }">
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

        <view class="glass-input-box mt-24" :class="{ focus: focusField === 'confirm' }">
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
          class="login-btn-prime" 
          :class="{ disabled: !canSubmit, loading: submitting }" 
          @tap="handleRegister"
        >
          <text v-if="!submitting">完成注册</text>
          <text v-else>正在写入...</text>
          <view class="btn-shimmer" v-if="!submitting"></view>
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

uni.getSystemInfo({ success: (i) => { statusBarHeight.value = i.statusBarHeight || 44 } })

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
  background: #f0f4f8;
  position: relative;
  overflow: hidden;
  padding: 0 48rpx 80rpx;
}

/* Background Effects */
.glow { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.35; z-index: 1; }
.glow.g1 { width: 500rpx; height: 500rpx; top: -100rpx; left: -50rpx; background: #ccfbf1; }
.glow.g2 { width: 400rpx; height: 400rpx; bottom: 5%; right: -100rpx; background: #e0f2fe; }
.glow.g3 { width: 300rpx; height: 300rpx; top: 20%; right: 30%; background: #f0fdfa; opacity: 0.2; }

.brand-sect {
  padding-top: 60rpx; text-align: center; margin-bottom: 60rpx; position: relative; z-index: 2;
}
.logo-box-glass {
  width: 140rpx; height: 140rpx; background: rgba(255,255,255,0.6);
  backdrop-filter: blur(20px); border-radius: 36rpx; margin: 0 auto 30rpx;
  display: flex; align-items: center; justify-content: center;
  border: 1px solid rgba(255,255,255,0.8);
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.03);
}
.logo-emoji { font-size: 64rpx; }
.brand-name { font-size: 44rpx; font-weight: 800; color: #1e293b; display: block; letter-spacing: 2rpx; }
.brand-desc { font-size: 24rpx; color: #64748b; margin-top: 10rpx; display: block; font-weight: 600; }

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

.card-title-row { display: flex; align-items: center; gap: 16rpx; margin-bottom: 50rpx; }
.c-title { font-size: 34rpx; font-weight: 800; color: #334155; }
.c-dot { width: 12rpx; height: 12rpx; background: #2dd4bf; border-radius: 50%; box-shadow: 0 0 12rpx rgba(45, 212, 191, 0.5); }

.glass-input-box {
  display: flex; align-items: center; height: 100rpx;
  background: rgba(255,255,255,0.5); border-radius: 28rpx;
  border: 1px solid #f1f5f9; padding: 0 28rpx;
  transition: all 0.3s;
}
.glass-input-box.focus {
  background: #ffffff;
  border-color: #2dd4bf;
  box-shadow: 0 10rpx 30rpx rgba(45, 212, 191, 0.05);
}

.i-icon { font-size: 32rpx; margin-right: 20rpx; opacity: 0.7; }
.real-input { flex: 1; height: 100%; color: #1e293b; font-size: 30rpx; font-weight: 600; }
.p-class { color: #94a3b8; font-size: 28rpx; font-weight: 500; }

.action-row { margin-top: 64rpx; }
.login-btn-prime {
  height: 110rpx; background: linear-gradient(135deg, #2dd4bf, #0d9488);
  border-radius: 32rpx; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 34rpx; font-weight: 800;
  box-shadow: 0 20rpx 40rpx rgba(13, 148, 136, 0.2);
  position: relative; overflow: hidden;
}
.login-btn-prime.disabled { opacity: 0.5; filter: grayscale(1); pointer-events: none; }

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
.f-link { font-size: 28rpx; color: #2dd4bf; font-weight: 800; }

.bottom-legal { text-align: center; margin-top: 60rpx; position: relative; z-index: 2; }
.bottom-legal text { font-size: 22rpx; color: #cbd5e1; font-family: monospace; letter-spacing: 2rpx; font-weight: 600; }

.mt-24 { margin-top: 24rpx; }
</style>
