<template>
  <view class="container">
    <view class="header">
      <text class="title">欢迎回来</text>
      <text class="subtitle">登录 LACC 低空冷链，享受极速鲜活</text>
    </view>

    <view class="form-area">
      <view class="input-group">
        <uni-icons type="phone" size="20" color="#94a3b8"></uni-icons>
        <input 
          class="input" 
          type="number" 
          placeholder="请输入手机号" 
          v-model="phone" 
          maxlength="11"
        />
      </view>
      
      <view class="input-group">
        <uni-icons type="locked" size="20" color="#94a3b8"></uni-icons>
        <input 
          class="input" 
          type="password" 
          placeholder="请输入密码" 
          v-model="password"
        />
      </view>

      <button 
        class="submit-btn" 
        :class="{ disabled: !isValid }" 
        @click="handleLogin"
        :loading="loading"
      >
        登录
      </button>

      <view class="links">
        <text class="link" @click="goToRegister">注册账号</text>
        <text class="divider">|</text>
        <text class="link">忘记密码</text>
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

const isValid = computed(() => {
  return phone.value.length === 11 && password.value.length >= 6;
});

async function handleLogin() {
  if (!isValid.value || loading.value) return;

  loading.value = true;
  try {
    const res = await login({
      phone: phone.value,
      password: password.value
    });
    
    // 保存 Token 和用户信息
    uni.setStorageSync('token', res.token);
    uni.setStorageSync('userInfo', res.user);
    
    uni.showToast({ title: '登录成功', icon: 'success' });
    
    // 延迟跳转
    setTimeout(() => {
      uni.navigateBack();
    }, 1500);
    
  } catch (error) {
    console.error('Login error:', error);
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
  padding: 60rpx;
  min-height: 100vh;
  background: #fff;
}

.header {
  margin-top: 100rpx;
  margin-bottom: 80rpx;
  
  .title {
    font-size: 56rpx;
    font-weight: 900;
    color: #1e1b4b;
    display: block;
    margin-bottom: 16rpx;
  }
  
  .subtitle {
    font-size: 28rpx;
    color: #64748b;
  }
}

.form-area {
  .input-group {
    background: #f8fafc;
    border-radius: 24rpx;
    padding: 0 30rpx;
    height: 100rpx;
    display: flex;
    align-items: center;
    gap: 20rpx;
    margin-bottom: 30rpx;
    
    .input {
      flex: 1;
      height: 100%;
      font-size: 30rpx;
      color: #1e1b4b;
    }
  }
}

.submit-btn {
  margin-top: 60rpx;
  background: $primary;
  color: #fff;
  border-radius: 99rpx;
  font-size: 32rpx;
  font-weight: 700;
  height: 100rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
  
  &.disabled {
    background: #cbd5e1;
    opacity: 0.7;
  }
  
  &:active {
    transform: scale(0.98);
  }
}

.links {
  margin-top: 40rpx;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 30rpx;
  
  .link {
    font-size: 26rpx;
    color: $primary;
    font-weight: 600;
  }
  
  .divider {
    color: #cbd5e1;
    font-size: 24rpx;
  }
}
</style>
