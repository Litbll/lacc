<template>
  <view class="container fade-in">
    <!-- Premium Header -->
    <view class="header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="header-content">
        <text class="title">购物车</text>
        <view class="subtitle-group">
          <text class="subtitle">精品鲜活 · 极速直达</text>
          <text class="count-badge">{{ cartItems.length }}</text>
        </view>
      </view>
      <view class="header-action" v-if="cartItems.length > 0" @click="toggleEdit">
        <text>{{ isEditing ? '完成' : '管理' }}</text>
      </view>
    </view>

    <!-- Sophisticated Empty State -->
    <view v-if="cartItems.length === 0" class="empty-state">
      <view class="empty-icon-box">
        <view class="uav-ring"></view>
        <uni-icons type="cart-filled" size="64" color="#e2e8f0"></uni-icons>
      </view>
      <text class="empty-title">购物车暂无商品</text>
      <text class="empty-desc">济南同城鲜活直达，快去选购吧</text>
      <view class="go-btn pressable" @click="goShopping">开启鲜活之旅</view>
    </view>

    <!-- Cart List: High-End Cards -->
    <scroll-view v-else class="cart-list" scroll-y shows-vertical-scroll-indicator="false">
      <view v-for="item in cartItems" :key="item.product.id" class="cart-item-wrapper">
        <view class="cart-item-card glass">
          <view class="selection-area" @click="toggleSelect(item.product.id)">
            <view class="custom-checkbox" :class="{ checked: item.selected }">
              <uni-icons v-if="item.selected" type="checkmarkempty" size="14" color="#fff"></uni-icons>
            </view>
          </view>

          <view class="product-visual" :style="{ background: item.product.color || '#f8fafc' }">
            <image v-if="item.product.image_url" class="img" :src="item.product.image_url" mode="aspectFill"></image>
            <text v-else class="emoji">{{ item.product.emoji || '🥚' }}</text>
          </view>

          <view class="product-info">
            <view class="top-row">
              <text class="name">{{ item.product.name }}</text>
              <view class="sku-tag">标准价</view>
            </view>
            
            <view class="mid-row">
              <view class="delivery-tag">
                <uni-icons type="paperplane-filled" size="10" color="#6366f1"></uni-icons>
                <text>无人机直达</text>
              </view>
            </view>

            <view class="bottom-row">
              <view class="price-box">
                <text class="symbol">¥</text>
                <text class="val">{{ item.product.price }}</text>
              </view>
              
              <view class="qty-stepper">
                <view class="step-btn" @click="decreaseQty(item.product.id, item.quantity)">
                  <uni-icons type="minus" size="14" color="#1e1b4b"></uni-icons>
                </view>
                <text class="qty-num">{{ item.quantity }}</text>
                <view class="step-btn" @click="increaseQty(item.product.id, item.quantity)">
                  <uni-icons type="plus" size="14" color="#1e1b4b"></uni-icons>
                </view>
              </view>
            </view>
          </view>
          
          <view class="remove-trigger" v-if="isEditing" @click="removeItem(item.product.id)">
            <uni-icons type="trash-filled" size="20" color="#f43f5e"></uni-icons>
          </view>
        </view>
      </view>
      <view class="list-end">已经到底啦</view>
      <view class="safe-pad"></view>
    </scroll-view>

    <!-- Checkout Bar: Glassmorphism -->
    <view v-if="cartItems.length > 0" class="checkout-bar-wrapper">
      <view class="checkout-bar glass">
        <view class="all-select" @click="toggleAll">
          <view class="custom-checkbox" :class="{ checked: isAllSelected }">
            <uni-icons v-if="isAllSelected" type="checkmarkempty" size="14" color="#fff"></uni-icons>
          </view>
          <text>全选</text>
        </view>
        
        <view class="price-summary">
          <text class="label">合计</text>
          <view class="amount">
            <text class="symbol">¥</text>
            <text class="val">{{ totalPrice.toFixed(2) }}</text>
          </view>
        </view>

        <view class="pay-btn pressable" @click="goCheckout">
          <text>立即结算</text>
          <view class="count-chip">{{ selectedCount }}</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { onShow } from '@dcloudio/uni-app';
import {
  getCart,
  updateQuantity,
  removeFromCart,
  toggleSelect as toggleSelectItem,
  toggleSelectAll,
  getSelectedItems,
  getTotalPrice,
  type CartItem,
} from '@/utils/cart';
import { isLoggedIn } from '@/api/auth';
import { useSystemInfo } from '@/hooks/useSystemInfo';

const { statusBarHeight } = useSystemInfo();

const cartItems = ref<CartItem[]>([]);
const isEditing = ref(false);
const hasPromptedLogin = ref(false);

const totalPrice = computed(() => getTotalPrice());
const selectedCount = computed(() => getSelectedItems().length);
const isAllSelected = computed(() => {
  if (cartItems.value.length === 0) return false;
  return cartItems.value.every(item => item.selected);
});

function ensureLogin(): boolean {
  if (isLoggedIn()) return true;
  cartItems.value = [];
  if (hasPromptedLogin.value) return false;
  hasPromptedLogin.value = true;
  uni.showModal({
    title: '提示',
    content: '请登录后使用购物车',
    confirmText: '去登录',
    success: (res) => {
      hasPromptedLogin.value = false;
      if (res.confirm) {
        uni.navigateTo({ url: '/pages/auth/login' });
      } else {
        uni.switchTab({ url: '/pages/index/index' });
      }
    },
  });
  return false;
}

function refreshCart() {
  if (!ensureLogin()) return;
  cartItems.value = getCart();
}

function toggleEdit() {
  isEditing.value = !isEditing.value;
}

function toggleSelect(productId: number) {
  toggleSelectItem(productId);
  refreshCart();
}

function toggleAll() {
  toggleSelectAll(!isAllSelected.value);
  refreshCart();
}

function increaseQty(productId: number, currentQty: number) {
  updateQuantity(productId, currentQty + 1);
  refreshCart();
}

function decreaseQty(productId: number, currentQty: number) {
  if (currentQty > 1) {
    updateQuantity(productId, currentQty - 1);
    refreshCart();
  } else {
    removeItem(productId);
  }
}

function removeItem(productId: number) {
  uni.showModal({
    title: '移除商品',
    content: '确定要从购物车中移除吗？',
    confirmColor: '#f43f5e',
    success: (res) => {
      if (res.confirm) {
        removeFromCart(productId);
        refreshCart();
      }
    }
  });
}

function goShopping() {
  uni.switchTab({ url: '/pages/index/index' });
}

function goCheckout() {
  const selected = getSelectedItems();
  if (selected.length === 0) {
    uni.showToast({ title: '请选择结算商品', icon: 'none' });
    return;
  }

  if (!isLoggedIn()) {
    uni.showModal({
      title: '提示',
      content: '请先登录后再进行结算',
      confirmText: '去登录',
      success: (res) => {
        if (res.confirm) {
          uni.navigateTo({ url: '/pages/auth/login' });
        }
      }
    });
    return;
  }

  uni.navigateTo({ url: '/pages/order/checkout' });
}

onShow(() => {
  refreshCart();
});

onMounted(() => {
  refreshCart();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
}

.header {
  background: #fff;
  padding: 20rpx 40rpx 32rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(0,0,0,0.03);

  .header-content {
    .title { font-size: 40rpx; font-weight: 900; color: #1e1b4b; display: block; }
    .subtitle-group {
      display: flex;
      align-items: center;
      gap: 12rpx;
      margin-top: 4rpx;
      .subtitle { font-size: 22rpx; color: #94a3b8; font-weight: 600; }
      .count-badge {
        padding: 2rpx 10rpx;
        background: #e0e7ff;
        color: #6366f1;
        font-size: 18rpx;
        font-weight: 800;
        border-radius: 8rpx;
      }
    }
  }
  
  .header-action {
    text { font-size: 26rpx; color: #64748b; font-weight: 700; }
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 200rpx;

  .empty-icon-box {
    width: 200rpx;
    height: 200rpx;
    position: relative;
    display: grid;
    place-items: center;
    margin-bottom: 60rpx;

    .uav-ring {
      position: absolute;
      inset: 0;
      border: 2rpx dashed #cbd5e1;
      border-radius: 50%;
      animation: rotate 20s linear infinite;
    }
  }

  .empty-title { font-size: 36rpx; font-weight: 900; color: #1e1b4b; margin-bottom: 16rpx; }
  .empty-desc { font-size: 24rpx; color: #94a3b8; margin-bottom: 80rpx; font-weight: 600; }
  
  .go-btn {
    padding: 20rpx 80rpx;
    background: #1e1b4b;
    color: #fff;
    border-radius: 99rpx;
    font-size: 28rpx;
    font-weight: 800;
    box-shadow: 0 20rpx 40rpx rgba(30, 27, 75, 0.2);
  }
}

@keyframes rotate { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.cart-list {
  padding: 32rpx;
}

.cart-item-wrapper {
  margin-bottom: 32rpx;
}

.cart-item-card {
  padding: 32rpx;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
  position: relative;
  overflow: hidden;

  .selection-area {
    width: 44rpx;
    height: 44rpx;
    display: grid;
    place-items: center;
  }

  .custom-checkbox {
    width: 44rpx;
    height: 44rpx;
    border-radius: 16rpx;
    border: 4rpx solid #e2e8f0;
    display: grid;
    place-items: center;
    transition: all 0.2s;
    &.checked { background: #6366f1; border-color: #6366f1; }
  }

  .product-visual {
    width: 140rpx;
    height: 140rpx;
    border-radius: 28rpx;
    display: grid;
    place-items: center;
    overflow: hidden;
    .img { width: 100%; height: 100%; }
    .emoji { font-size: 64rpx; }
  }

  .product-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 12rpx;

    .top-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      .name { font-size: 30rpx; font-weight: 900; color: #1e1b4b; flex: 1; }
      .sku-tag { font-size: 18rpx; color: #94a3b8; background: #f1f5f9; padding: 2rpx 10rpx; border-radius: 6rpx; }
    }
    
    .mid-row {
      .delivery-tag {
        display: inline-flex;
        align-items: center;
        gap: 6rpx;
        padding: 4rpx 12rpx;
        background: #eef2ff;
        border-radius: 8rpx;
        text { font-size: 18rpx; color: #6366f1; font-weight: 700; }
      }
    }

    .bottom-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 10rpx;

      .price-box {
        .symbol { font-size: 24rpx; color: #6366f1; font-weight: 800; }
        .val { font-size: 40rpx; color: #6366f1; font-weight: 900; margin-left: 4rpx; }
      }
      
      .qty-stepper {
        display: flex;
        align-items: center;
        background: #f1f5f9;
        border-radius: 16rpx;
        padding: 4rpx;
        .step-btn {
          width: 52rpx;
          height: 52rpx;
          display: grid;
          place-items: center;
        }
        .qty-num { font-size: 28rpx; font-weight: 900; color: #1e1b4b; min-width: 44rpx; text-align: center; }
      }
    }
  }
}

.remove-trigger {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 100rpx;
  background: rgba(244, 63, 94, 0.05);
  display: grid;
  place-items: center;
}

.list-end { text-align: center; padding: 40rpx; font-size: 22rpx; color: #cbd5e1; font-weight: 600; }

.checkout-bar-wrapper {
  position: fixed;
  bottom: 24rpx;
  left: 24rpx;
  right: 24rpx;
  z-index: 1000;
  
  .checkout-bar {
    height: 128rpx;
    padding: 0 12rpx 0 40rpx;
    border-radius: 64rpx;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 24rpx 64rpx rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.4);
    backdrop-filter: blur(16px);
  }
}

.all-select {
  display: flex;
  align-items: center;
  gap: 16rpx;
  text { font-size: 26rpx; color: #475569; font-weight: 800; }
}

.price-summary {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  margin-right: 32rpx;
  .label { font-size: 20rpx; color: #94a3b8; font-weight: 700; }
  .amount {
    .symbol { font-size: 24rpx; color: #1e1b4b; font-weight: 800; }
    .val { font-size: 44rpx; color: #1e1b4b; font-weight: 900; }
  }
}

.pay-btn {
  height: 104rpx;
  padding: 0 48rpx;
  background: #1e1b4b;
  color: #fff;
  border-radius: 52rpx;
  display: flex;
  align-items: center;
  gap: 16rpx;
  text { font-size: 28rpx; font-weight: 800; letter-spacing: 2rpx; }
  .count-chip {
    padding: 2rpx 12rpx;
    background: rgba(255,255,255,0.2);
    border-radius: 12rpx;
    font-size: 22rpx;
    font-weight: 900;
  }
}

.safe-pad { height: 160rpx; @include safe-bottom; }
</style>
