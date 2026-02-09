<template>
  <view class="container">
    <scroll-view class="content" scroll-y>
      <!-- Account Security -->
      <view class="section">
        <view class="section-title">账户安全</view>
        <view class="menu-list">
          <view class="menu-item" @click="changePassword">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #6366f1, #8b5cf6);">
                <uni-icons type="locked" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">修改密码</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="changePhone">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #10b981, #059669);">
                <uni-icons type="phone" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">更换手机号</text>
            </view>
            <view class="menu-right">
              <text class="value">138****8000</text>
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="manageDevices">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
                <uni-icons type="settings" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">登录设备管理</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
        </view>
      </view>

      <!-- Notification Settings -->
      <view class="section">
        <view class="section-title">通知设置</view>
        <view class="menu-list">
          <view class="menu-item">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #3b82f6, #2563eb);">
                <uni-icons type="notification" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">订单通知</text>
            </view>
            <view class="menu-right">
              <switch :checked="settings.orderNotify" @change="settings.orderNotify = ($event as any).detail.value" color="#6366f1" />
            </view>
          </view>
          <view class="menu-item">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #ec4899, #db2777);">
                <uni-icons type="flag" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">优惠活动</text>
            </view>
            <view class="menu-right">
              <switch :checked="settings.promoNotify" @change="settings.promoNotify = ($event as any).detail.value" color="#6366f1" />
            </view>
          </view>
          <view class="menu-item">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #8b5cf6, #7c3aed);">
                <uni-icons type="chatbubble" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">消息推送</text>
            </view>
            <view class="menu-right">
              <switch :checked="settings.messageNotify" @change="settings.messageNotify = ($event as any).detail.value" color="#6366f1" />
            </view>
          </view>
        </view>
      </view>

      <!-- General Settings -->
      <view class="section">
        <view class="section-title">通用设置</view>
        <view class="menu-list">
          <view class="menu-item" @click="clearCache">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #06b6d4, #0891b2);">
                <uni-icons type="trash" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">清除缓存</text>
            </view>
            <view class="menu-right">
              <text class="value">{{ cacheSize }}</text>
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="checkUpdate">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #84cc16, #65a30d);">
                <uni-icons type="refresh" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">检查更新</text>
            </view>
            <view class="menu-right">
              <text class="value">当前版本 {{ version }}</text>
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="aboutUs">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #f97316, #ea580c);">
                <uni-icons type="info" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">关于我们</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
        </view>
      </view>

      <!-- Privacy Settings -->
      <view class="section">
        <view class="section-title">隐私设置</view>
        <view class="menu-list">
          <view class="menu-item" @click="privacyPolicy">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #64748b, #475569);">
                <uni-icons type="eye" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">隐私政策</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="userAgreement">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #64748b, #475569);">
                <uni-icons type="compose" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">用户协议</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
          <view class="menu-item" @click="dataManage">
            <view class="menu-left">
              <view class="icon" style="background: linear-gradient(135deg, #64748b, #475569);">
                <uni-icons type="cloud-download" size="18" color="#fff"></uni-icons>
              </view>
              <text class="label">个人信息管理</text>
            </view>
            <view class="menu-right">
              <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
            </view>
          </view>
        </view>
      </view>

      <!-- Logout -->
      <view class="logout-section">
        <button class="btn-logout" @click="logout">退出登录</button>
      </view>

      <view class="safe-bottom"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue';

const statusBarHeight = ref(0);
const cacheSize = ref('12.5 MB');
const version = ref('1.2.0');

const settings = reactive({
  orderNotify: true,
  promoNotify: true,
  messageNotify: true,
});

onMounted(() => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
});

function changePassword() {
  uni.showToast({ title: '功能开发中', icon: 'none' });
}

function changePhone() {
  uni.showToast({ title: '功能开发中', icon: 'none' });
}

function manageDevices() {
  uni.showToast({ title: '功能开发中', icon: 'none' });
}

function clearCache() {
  uni.showModal({
    title: '清除缓存',
    content: '确定要清除缓存吗？',
    success: (res) => {
      if (res.confirm) {
        uni.showLoading({ title: '清除中...' });
        setTimeout(() => {
          uni.hideLoading();
          cacheSize.value = '0 B';
          uni.showToast({ title: '清除成功', icon: 'success' });
        }, 1000);
      }
    }
  });
}

function checkUpdate() {
  uni.showLoading({ title: '检查中...' });
  setTimeout(() => {
    uni.hideLoading();
    uni.showToast({ title: '已是最新版本', icon: 'success' });
  }, 1000);
}

function aboutUs() {
  uni.showModal({
    title: '关于 LACC',
    content: 'LACC 低空冷链物流平台\n\n版本：1.2.0\n致力于为您提供极速、新鲜的冷链配送服务',
    showCancel: false
  });
}

function privacyPolicy() {
  uni.navigateTo({ url: '/pages/webview?url=https://lacc.com/privacy' });
}

function userAgreement() {
  uni.navigateTo({ url: '/pages/webview?url=https://lacc.com/agreement' });
}

function dataManage() {
  uni.showToast({ title: '功能开发中', icon: 'none' });
}

function logout() {
  uni.showModal({
    title: '退出登录',
    content: '确定要退出登录吗？',
    confirmColor: '#f43f5e',
    success: (res) => {
      if (res.confirm) {
        uni.removeStorageSync('token');
        uni.removeStorageSync('userInfo');
        uni.showToast({ title: '已退出', icon: 'success' });
        setTimeout(() => {
          uni.reLaunch({ url: '/pages/auth/login' });
        }, 1500);
      }
    }
  });
}

function goBack() {
  uni.navigateBack();
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.content {
  height: calc(100vh - 100rpx - v-bind(statusBarHeight));

  .section {
    margin-bottom: 20rpx;
    background: #fff;

    .section-title {
      font-size: 26rpx;
      color: #94a3b8;
      padding: 20rpx 30rpx;
      border-bottom: 1rpx solid #f8fafc;
    }

    .menu-list {
      .menu-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 24rpx 30rpx;
        border-bottom: 1rpx solid #f8fafc;

        &:last-child {
          border-bottom: none;
        }

        .menu-left {
          display: flex;
          align-items: center;
          gap: 20rpx;

          .icon {
            width: 56rpx;
            height: 56rpx;
            border-radius: 16rpx;
            display: flex;
            align-items: center;
            justify-content: center;
          }

          .label {
            font-size: 28rpx;
            color: #1e293b;
          }
        }

        .menu-right {
          display: flex;
          align-items: center;
          gap: 12rpx;

          .value {
            font-size: 26rpx;
            color: #94a3b8;
          }
        }
      }
    }
  }

  .logout-section {
    padding: 40rpx 30rpx;

    .btn-logout {
      width: 100%;
      height: 88rpx;
      background: #fee2e2;
      color: #f43f5e;
      font-size: 30rpx;
      border-radius: 44rpx;
      border: none;

      &::after {
        border: none;
      }
    }
  }

  .safe-bottom {
    height: calc(40rpx + env(safe-area-inset-bottom));
  }
}
</style>
