<template>
  <view class="container">
    <!-- Header -->
    <view class="header">
      <text class="title">购物车</text>
      <text class="count">({{ cartItems.length }}件商品)</text>
    </view>

    <!-- Empty State -->
    <view v-if="cartItems.length === 0" class="empty-state">
      <text class="emoji">🛒</text>
      <text class="tip">购物车空空如也</text>
      <view class="go-shopping" @click="goShopping">去逛逛</view>
    </view>

    <!-- Cart List -->
    <scroll-view v-else class="cart-list" scroll-y>
      <view v-for="item in cartItems" :key="item.product.id" class="cart-item">
        <view class="checkbox" @click="toggleSelect(item.product.id)">
          <uni-icons 
            :type="item.selected ? 'checkbox-filled' : 'circle'" 
            :color="item.selected ? '#6366f1' : '#cbd5e1'" 
            size="24"
          ></uni-icons>
        </view>

        <view class="product-img" :style="{ background: item.product.color || '#f1f5f9' }">
          <text class="emoji">{{ item.product.emoji || '📦' }}</text>
        </view>

        <view class="product-info">
          <text class="name">{{ item.product.name }}</text>
          <text class="desc">{{ item.product.cold_chain_type === 'FROZEN' ? '冷冻配送' : '保鲜配送' }}</text>
          <view class="bottom-row">
            <text class="price">¥{{ item.product.price }}</text>
            <view class="quantity-control">
              <view class="btn" @click="decreaseQty(item.product.id, item.quantity)">
                <uni-icons type="minus" size="14" color="#64748b"></uni-icons>
              </view>
              <text class="qty">{{ item.quantity }}</text>
              <view class="btn" @click="increaseQty(item.product.id, item.quantity)">
                <uni-icons type="plus" size="14" color="#64748b"></uni-icons>
              </view>
            </view>
          </view>
        </view>

        <view class="delete-btn" @click="removeItem(item.product.id)">
          <uni-icons type="trash" size="20" color="#f43f5e"></uni-icons>
        </view>
      </view>
    </scroll-view>

    <!-- Bottom Bar -->
    <view v-if="cartItems.length > 0" class="bottom-bar">
      <view class="left">
        <view class="checkbox" @click="toggleAll">
          <uni-icons 
            :type="isAllSelected ? 'checkbox-filled' : 'circle'" 
            :color="isAllSelected ? '#6366f1' : '#cbd5e1'" 
            size="24"
          ></uni-icons>
          <text class="label">全选</text>
        </view>
        <view class="total">
          <text class="label">合计：</text>
          <text class="price">¥{{ totalPrice.toFixed(2) }}</text>
        </view>
      </view>
      <view class="checkout-btn" @click="goCheckout">
        <text>结算 ({{ selectedCount }})</text>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { getCart, updateQuantity, removeFromCart, toggleSelect as toggleSelectItem, toggleSelectAll, getSelectedItems, getTotalPrice } from '@/utils/cart';
import { isLoggedIn } from '@/api/auth';

const cartItems = ref(getCart());
const totalPrice = computed(() => getTotalPrice());
const selectedCount = computed(() => getSelectedItems().length);
const isAllSelected = computed(() => {
  if (cartItems.value.length === 0) return false;
  return cartItems.value.every(item => item.selected);
});

function refreshCart() {
  cartItems.value = getCart();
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
    title: '确认删除',
    content: '确定要从购物车中移除该商品吗？',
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
    uni.showToast({ title: '请选择商品', icon: 'none' });
    return;
  }

  // 检查登录状态
  if (!isLoggedIn()) {
    uni.showModal({
      title: '需要登录',
      content: '下单需要先登录，是否前往登录？',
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

onMounted(() => {
  refreshCart();
});
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  padding: 30rpx 40rpx;
  display: flex;
  align-items: baseline;
  gap: 12rpx;
  border-bottom: 1px solid #f1f5f9;

  .title { font-size: 36rpx; font-weight: 900; color: #1e1b4b; }
  .count { font-size: 24rpx; color: #94a3b8; }
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100rpx 0;

  .emoji { font-size: 120rpx; margin-bottom: 40rpx; opacity: 0.3; }
  .tip { font-size: 28rpx; color: #94a3b8; margin-bottom: 60rpx; }
  .go-shopping {
    padding: 16rpx 60rpx;
    background: $primary;
    color: #fff;
    border-radius: 99rpx;
    font-size: 28rpx;
    font-weight: 700;
  }
}

.cart-list {
  flex: 1;
  padding: 20rpx 30rpx 200rpx;
}

.cart-item {
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx;
  margin-bottom: 20rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.03);

  .checkbox {
    flex-shrink: 0;
  }

  .product-img {
    width: 140rpx;
    height: 140rpx;
    border-radius: 16rpx;
    flex-shrink: 0;
    display: grid;
    place-items: center;
    .emoji { font-size: 60rpx; }
  }

  .product-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8rpx;

    .name { font-size: 28rpx; font-weight: 800; color: #1e1b4b; }
    .desc { font-size: 22rpx; color: #94a3b8; }

    .bottom-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 12rpx;

      .price { font-size: 32rpx; font-weight: 900; color: $primary; }
    }
  }

  .quantity-control {
    display: flex;
    align-items: center;
    gap: 16rpx;

    .btn {
      width: 48rpx;
      height: 48rpx;
      border-radius: 12rpx;
      background: #f1f5f9;
      display: grid;
      place-items: center;
    }

    .qty { font-size: 28rpx; font-weight: 700; color: #1e1b4b; min-width: 40rpx; text-align: center; }
  }

  .delete-btn {
    flex-shrink: 0;
    padding: 12rpx;
  }
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  padding: 20rpx 30rpx;
  @include safe-bottom;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-top: 1px solid #f1f5f9;
  z-index: 100;

  .left {
    display: flex;
    align-items: center;
    gap: 40rpx;

    .checkbox {
      display: flex;
      align-items: center;
      gap: 12rpx;
      .label { font-size: 26rpx; color: #475569; font-weight: 600; }
    }

    .total {
      .label { font-size: 24rpx; color: #64748b; }
      .price { font-size: 36rpx; font-weight: 900; color: $primary; }
    }
  }

  .checkout-btn {
    padding: 16rpx 48rpx;
    background: $primary;
    color: #fff;
    border-radius: 99rpx;
    font-size: 28rpx;
    font-weight: 800;
  }
}
</style>
