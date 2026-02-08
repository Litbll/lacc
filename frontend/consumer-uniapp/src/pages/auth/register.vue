<template>
  <view class="container">
    <view class="header">
      <text class="title">创建账号</text>
      <text class="subtitle">注册 LACC，开启您的低空物流之旅</text>
    </view>

    <view class="form-area">
      <view class="input-group">
        <uni-icons type="person" size="20" color="#94a3b8"></uni-icons>
        <input 
          class="input" 
          type="text" 
          placeholder="请输入昵称" 
          v-model="name"
        />
      </view>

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
          placeholder="设置登录密码" 
          v-model="password"
        />
      </view>

      <view class="input-group">
        <uni-icons type="locked" size="20" color="#94a3b8"></uni-icons>
        <input 
          class="input" 
          type="password" 
          placeholder="确认登录密码" 
          v-model="confirmPassword"
        />
      </view>

      <button 
        class="submit-btn" 
        :class="{ disabled: !isValid }" 
        @click="handleRegister"
        :loading="loading"
      >
        立即注册
      </button>

      <view class="links">
        <text class="text">已有账号？</text>
        <text class="link" @click="goToLogin">去登录</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { post } from '@/utils/request';

const name = ref('');
const phone = ref('');
const password = ref('');
const confirmPassword = ref('');
const loading = ref(false);

const isValid = computed(() => {
  return name.value.length >= 2 && 
         phone.value.length === 11 && 
         password.value.length >= 6 && 
         password.value === confirmPassword.value;
});

async function handleRegister() {
  if (!isValid.value || loading.value) return;

  loading.value = true;
  try {
    // 假设后端有注册接口 /auth/register
    await post('/auth/register', {
      name: name.value,
      phone: phone.value,
      password: password.value
    });
    
    uni.showToast({ title: '注册成功', icon: 'success' });
    
    setTimeout(() => {
      uni.redirectTo({ url: '/pages/auth/login' });
    }, 1500);
    
  } catch (error) {
    console.error('Register error:', error);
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
  padding: 60rpx;
  min-height: 100vh;
  background: #fff;
}

.header {
  margin-top: 60rpx;
  margin-bottom: 60rpx;
  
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
}

.links {
  margin-top: 40rpx;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12rpx;
  
  .text { font-size: 26rpx; color: #94a3b8; }
  .link { font-size: 26rpx; color: $primary; font-weight: 600; }
}
</style>
