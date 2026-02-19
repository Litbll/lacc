<template>
  <view class="register-page">
    <view class="register-bg"></view>
    <view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>

    <view class="register-header fade-in">
      <view class="brand-icon">🚁</view>
      <text class="brand-title">创建账号</text>
      <text class="brand-subtitle">加入低空冷链，新鲜触手可及</text>
    </view>

    <view class="register-card fade-in" style="animation-delay: 0.1s">
      <view class="input-group">
        <view class="input-item">
          <text class="input-icon">👤</text>
          <input v-model="name" maxlength="20" placeholder="用户名（2-20字）" class="input-field" />
        </view>
        <view class="input-item">
          <text class="input-icon">📱</text>
          <input v-model="phone" type="number" maxlength="11" placeholder="手机号" class="input-field" />
        </view>
        <view class="input-item">
          <text class="input-icon">🔒</text>
          <input v-model="password" :password="true" maxlength="32" placeholder="密码（至少6位）" class="input-field" />
        </view>
        <view class="input-item">
          <text class="input-icon">🔒</text>
          <input v-model="confirmPassword" :password="true" maxlength="32" placeholder="确认密码" class="input-field" @confirm="handleRegister" />
        </view>
      </view>

      <button
        class="btn btn-primary btn-block register-btn"
        :class="{ 'btn-disabled': !canSubmit || submitting }"
        :loading="submitting"
        @tap="handleRegister"
      >
        注 册
      </button>

      <view class="register-footer">
        <text class="footer-text">已有账号？</text>
        <text class="footer-link" @tap="goLogin">去登录</text>
      </view>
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

uni.getSystemInfo({ success: (i) => { statusBarHeight.value = i.statusBarHeight || 44 } })

const canSubmit = computed(() =>
  name.value.length >= 2 &&
  phone.value.length >= 6 &&
  password.value.length >= 6 &&
  confirmPassword.value === password.value
)

async function handleRegister() {
  if (!canSubmit.value || submitting.value) return
  if (password.value !== confirmPassword.value) {
    uni.showToast({ title: '两次密码不一致', icon: 'none' })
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
    //
  } finally {
    submitting.value = false
  }
}

function goLogin() {
  uni.navigateBack()
}
</script>

<style scoped>
.register-page { min-height: 100vh; position: relative; overflow: hidden; }
.register-bg {
  position: absolute; top: 0; left: 0; right: 0;
  height: 55vh;
  background: linear-gradient(160deg, #2C3E50 0%, #3D5166 40%, #5A7A99 100%);
  border-radius: 0 0 60rpx 60rpx;
}
.register-header {
  position: relative; z-index: 2;
  display: flex; flex-direction: column; align-items: center;
  padding-top: 80rpx; margin-bottom: 60rpx;
}
.brand-icon { font-size: 64rpx; margin-bottom: 16rpx; }
.brand-title { font-size: 42rpx; font-weight: 700; color: #FFF; letter-spacing: 4rpx; }
.brand-subtitle { font-size: 24rpx; color: rgba(255,255,255,0.7); margin-top: 8rpx; }
.register-card {
  position: relative; z-index: 2;
  margin: 0 40rpx; padding: 48rpx 40rpx;
  background: #FFF; border-radius: 24rpx;
  box-shadow: 0 8rpx 60rpx rgba(0,0,0,0.1);
}
.input-group { margin-bottom: 32rpx; }
.input-item {
  display: flex; align-items: center;
  height: 92rpx; border-bottom: 2rpx solid var(--color-divider);
  margin-bottom: 4rpx;
}
.input-icon { font-size: 32rpx; margin-right: 20rpx; width: 44rpx; text-align: center; }
.input-field { flex: 1; height: 92rpx; font-size: 28rpx; color: var(--color-text); }
.register-btn { margin-top: 12rpx; height: 92rpx; font-size: 32rpx; letter-spacing: 8rpx; }
.register-footer { display: flex; justify-content: center; margin-top: 32rpx; }
.footer-text { font-size: 26rpx; color: var(--color-text-secondary); }
.footer-link { font-size: 26rpx; color: var(--color-accent); font-weight: 600; margin-left: 8rpx; }
</style>
