<template>
  <view class="cart-page">
    <!-- Empty -->
    <view class="empty-state" v-if="!cartStore.loading && !cartStore.items.length">
      <text style="font-size:100rpx;margin-bottom:24rpx;">🛒</text>
      <text class="empty-text">购物车是空的</text>
      <button class="btn btn-primary btn-sm" @tap="goShopping">去逛逛</button>
    </view>

    <!-- Cart Items -->
    <view class="cart-list" v-else>
      <view
        v-for="item in cartStore.items"
        :key="item.product_id"
        class="cart-item card"
        :class="{ 'cart-disabled': item.stock <= 0 }"
      >
        <!-- Checkbox -->
        <view class="cart-check" @tap="cartStore.toggleCheck(item.product_id)">
          <view class="check-box" :class="{ checked: item.checked && item.stock > 0 }">
            <text v-if="item.checked && item.stock > 0">✓</text>
          </view>
        </view>

        <!-- Image -->
        <view class="cart-img-wrap" @tap="goProduct(item.product_id)">
          <image :src="item.image_url || '/static/placeholder.png'" mode="aspectFill" class="cart-img" />
          <view class="soldout-overlay" v-if="item.stock <= 0">
            <text class="soldout-text">售罄</text>
          </view>
        </view>

        <!-- Info -->
        <view class="cart-info">
          <text class="cart-name text-ellipsis-2">{{ item.name }}</text>
          <text class="price-sm">{{ item.unit_price.toFixed(2) }}</text>
          <!-- Quantity -->
          <view class="quantity-row" v-if="item.stock > 0">
            <view class="qty-btn" @tap="decreaseQty(item)">
              <text>−</text>
            </view>
            <text class="qty-num">{{ item.quantity }}</text>
            <view class="qty-btn" @tap="increaseQty(item)">
              <text>+</text>
            </view>
          </view>
          <text class="text-sm text-danger" v-else>该商品已售罄</text>
        </view>

        <!-- Delete -->
        <view class="cart-del" @tap="removeItem(item.product_id)">
          <text>🗑️</text>
        </view>
      </view>
    </view>

    <!-- Bottom Bar -->
    <view class="bottom-bar" v-if="cartStore.items.length">
      <view class="cart-check" @tap="cartStore.toggleAll()">
        <view class="check-box" :class="{ checked: cartStore.allChecked }">
          <text v-if="cartStore.allChecked">✓</text>
        </view>
        <text class="text-sm ml-sm">全选</text>
      </view>
      <view class="flex-1 flex items-end justify-center flex-col" style="flex-direction:column;align-items:flex-end;">
        <view class="flex items-center">
          <text class="text-md">合计：</text>
          <text class="price" style="font-size:36rpx;">{{ cartStore.totalPrice.toFixed(2) }}</text>
        </view>
        <text class="text-sm text-secondary">已选 {{ cartStore.checkedCount }} 件</text>
      </view>
      <button
        class="btn btn-primary ml-sm"
        :class="{ 'btn-disabled': !cartStore.checkedCount }"
        style="width:200rpx;"
        @tap="goCheckout"
      >去结算</button>
    </view>

    <view style="height: 140rpx;" v-if="cartStore.items.length"></view>
  </view>
</template>

<script setup lang="ts">
import { onShow } from '@dcloudio/uni-app'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()

onShow(() => {
  if (userStore.isLoggedIn) {
    cartStore.fetchCart()
  }
})

async function decreaseQty(item: any) {
  if (item.quantity <= 1) {
    removeItem(item.product_id)
    return
  }
  await cartStore.updateQuantity(item.product_id, item.quantity - 1)
}

async function increaseQty(item: any) {
  if (item.quantity >= item.stock) {
    uni.showToast({ title: `库存仅剩 ${item.stock} 件`, icon: 'none' })
    return
  }
  await cartStore.updateQuantity(item.product_id, item.quantity + 1)
}

async function removeItem(productId: number) {
  uni.showModal({
    title: '提示',
    content: '确定从购物车移除？',
    success: async (res) => {
      if (res.confirm) {
        await cartStore.removeItem(productId)
      }
    },
  })
}

function goProduct(id: number) {
  uni.navigateTo({ url: `/pages/product/detail?id=${id}` })
}

function goShopping() {
  uni.switchTab({ url: '/pages/index/index' })
}

function goCheckout() {
  if (!cartStore.checkedCount) return
  // Pass checked items data to confirm page
  const items = cartStore.checkedItems.map((i) => ({
    product_id: i.product_id,
    name: i.name,
    image_url: i.image_url,
    quantity: i.quantity,
    unit_price: i.unit_price,
  }))
  uni.setStorageSync('checkout_items', JSON.stringify(items))
  uni.navigateTo({ url: '/pages/order/confirm' })
}
</script>

<style scoped>
.cart-page { min-height: 100vh; background: var(--color-bg); padding: 16rpx; }

.cart-item {
  display: flex; align-items: center;
  padding: 20rpx; margin-bottom: 12rpx;
}
.cart-disabled { opacity: 0.6; }

.cart-check { display: flex; align-items: center; margin-right: 16rpx; }
.check-box {
  width: 40rpx; height: 40rpx;
  border: 3rpx solid var(--color-border);
  border-radius: 50%; display: flex;
  align-items: center; justify-content: center;
  font-size: 24rpx; color: #fff;
  transition: all 0.2s;
}
.check-box.checked {
  background: var(--color-primary);
  border-color: var(--color-primary);
}

.cart-img-wrap { position: relative; width: 160rpx; height: 160rpx; margin-right: 16rpx; flex-shrink: 0; }
.cart-img { width: 100%; height: 100%; border-radius: 12rpx; }

.cart-info { flex: 1; }
.cart-name { font-size: 26rpx; font-weight: 500; margin-bottom: 8rpx; }

.quantity-row { display: flex; align-items: center; margin-top: 12rpx; }
.qty-btn {
  width: 48rpx; height: 48rpx;
  border: 2rpx solid var(--color-border);
  border-radius: 50%; display: flex;
  align-items: center; justify-content: center;
  font-size: 28rpx; color: var(--color-text);
}
.qty-btn:active { background: var(--color-bg); }
.qty-num { min-width: 60rpx; text-align: center; font-size: 28rpx; font-weight: 600; }

.cart-del { padding: 16rpx; font-size: 32rpx; }
</style>
