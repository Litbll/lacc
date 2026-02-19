<template>
  <view class="cart-page">
    <!-- Navbar (Optional but good for consistency) -->
    <view class="nav-placeholder" :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="page-title">购物车</view>

    <!-- Empty State -->
    <view class="empty-state" v-if="!cartStore.loading && !cartStore.items.length">
      <view class="empty-icon-box">
        <text class="empty-emoji">🛒</text>
      </view>
      <text class="empty-text">您的购物车空空如也</text>
      <view class="go-shop-btn" @tap="goShopping">去选购新鲜好物</view>
    </view>

    <!-- Cart Items List -->
    <scroll-view scroll-y class="cart-scroll" v-else show-scrollbar="false">
      <view class="cart-list">
        <view
          v-for="item in cartStore.items"
          :key="item.product_id"
          class="cart-item-card"
          :class="{ 'item-disabled': item.stock <= 0 }"
        >
          <!-- Checkbox Section -->
          <view class="check-area" @tap="cartStore.toggleCheck(item.product_id)">
            <view class="custom-checkbox" :class="{ checked: item.checked && item.stock > 0 }">
              <text class="check-icon" v-if="item.checked && item.stock > 0">✓</text>
            </view>
          </view>

          <!-- Product Image -->
          <view class="prod-img-wrap" @tap="goProduct(item.product_id)">
            <image :src="item.image_url || '/static/placeholder.png'" mode="aspectFill" class="prod-img" />
            <view class="stock-mask" v-if="item.stock <= 0">
              <text>售罄</text>
            </view>
          </view>

          <!-- Main Info -->
          <view class="prod-info">
            <text class="prod-name text-ellipsis-2">{{ item.name }}</text>
            
            <view class="info-footer">
              <view class="price-box">
                <text class="symbol">¥</text>
                <text class="integer">{{ Math.floor(item.unit_price) }}</text>
                <text class="decimal">.{{ (item.unit_price % 1).toFixed(2).split('.')[1] || '00' }}</text>
              </view>

              <!-- Quantity Selector -->
              <view class="qty-selector" v-if="item.stock > 0">
                <view class="qty-btn minus" @tap.stop="decreaseQty(item)">
                  <text>−</text>
                </view>
                <text class="qty-val">{{ item.quantity }}</text>
                <view class="qty-btn plus" @tap.stop="increaseQty(item)">
                  <text>+</text>
                </view>
              </view>
              <text class="out-label" v-else>暂时无货</text>
            </view>
          </view>

          <!-- Actions -->
          <view class="item-actions">
            <view class="del-btn" @tap.stop="removeItem(item.product_id)">
              <text class="del-icon">✕</text>
            </view>
          </view>
        </view>
      </view>
      <view class="list-bottom-spacer"></view>
    </scroll-view>

    <!-- Bottom Settlement Bar (Glassmorphism) -->
    <view class="bottom-bar-wrap" v-if="cartStore.items.length">
      <view class="bottom-glass-pill">
        <!-- Select All Section -->
        <view class="all-check-area" @tap="cartStore.toggleAll()">
          <view class="custom-checkbox sm" :class="{ checked: cartStore.allChecked }">
            <text class="check-icon" v-if="cartStore.allChecked">✓</text>
          </view>
          <text class="all-check-label">全选</text>
        </view>

        <!-- Price Section (Optimized Alignment: Right) -->
        <view class="price-summary">
          <view class="total-row">
            <text class="total-label">合计：</text>
            <view class="total-price">
              <text class="symbol">¥</text>
              <text class="integer">{{ Math.floor(cartStore.totalPrice) }}</text>
              <text class="decimal">.{{ (cartStore.totalPrice % 1).toFixed(2).split('.')[1] || '00' }}</text>
            </view>
          </view>
          <text class="checked-count">已选 {{ cartStore.checkedCount }} 件商品</text>
        </view>

        <!-- Action Button (Beautified) -->
        <view 
          class="checkout-btn" 
          :class="{ disabled: !cartStore.checkedCount }" 
          @tap="goCheckout"
        >
          <text>去结算</text>
          <view class="btn-shimmer" v-if="cartStore.checkedCount"></view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { useCartStore } from '../../stores/cart'
import { useUserStore } from '../../stores/user'

const cartStore = useCartStore()
const userStore = useUserStore()
const statusBarHeight = ref(44)

onShow(() => {
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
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
    uni.showToast({ title: `库存有限`, icon: 'none' })
    return
  }
  await cartStore.updateQuantity(item.product_id, item.quantity + 1)
}

async function removeItem(productId: number) {
  uni.showModal({
    title: '移除确认',
    content: '确定要将该商品从购物车中移除吗？',
    confirmColor: '#f43f5e',
    success: async (res) => {
      if (res.confirm) {
        await cartStore.removeItem(productId)
        uni.showToast({ title: '已移除', icon: 'success' })
      }
    },
  })
}

function goProduct(id: number) { uni.navigateTo({ url: `/pages/product/detail?id=${id}` }) }
function goShopping() { uni.switchTab({ url: '/pages/index/index' }) }

function goCheckout() {
  if (!cartStore.checkedCount) return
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
.cart-page {
  min-height: 100vh;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
}

.page-title {
  padding: 20rpx 40rpx;
  font-size: 34rpx;
  font-weight: 800;
  color: #1e293b;
}

/* Empty State */
.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-bottom: 200rpx;
}
.empty-icon-box {
  width: 200rpx; height: 200rpx;
  background: #fff; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.03);
  margin-bottom: 40rpx;
}
.empty-emoji { font-size: 100rpx; opacity: 0.8; }
.empty-text { font-size: 28rpx; color: #94a3b8; font-weight: 600; margin-bottom: 50rpx; }
.go-shop-btn {
  padding: 20rpx 60rpx;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  color: #fff; font-size: 26rpx; font-weight: 700;
  border-radius: 40rpx; box-shadow: 0 10rpx 24rpx rgba(37, 99, 235, 0.2);
}

/* Scrollable List */
.cart-scroll { flex: 1; overflow: hidden; }
.cart-list { padding: 0 24rpx; }

.cart-item-card {
  display: flex; align-items: center;
  background: #fff; border-radius: 28rpx;
  padding: 24rpx; margin-bottom: 20rpx;
  box-shadow: 0 4rpx 20rpx rgba(0,0,0,0.02);
  transition: transform 0.2s;
  position: relative;
}
.item-disabled { opacity: 0.6; }

/* Custom Checkbox */
.check-area { padding: 0 20rpx 0 10rpx; }
.custom-checkbox {
  width: 42rpx; height: 42rpx;
  border: 3rpx solid #e2e8f0; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
}
.custom-checkbox.sm { width: 36rpx; height: 36rpx; }
.custom-checkbox.checked {
  background: #3b82f6; border-color: #3b82f6;
  box-shadow: 0 4rpx 10rpx rgba(59, 130, 246, 0.3);
}
.check-icon { color: #fff; font-size: 24rpx; font-weight: 800; }

/* Product Details */
.prod-img-wrap {
  width: 160rpx; height: 160rpx; border-radius: 18rpx;
  overflow: hidden; flex-shrink: 0; position: relative;
}
.prod-img { width: 100%; height: 100%; }
.stock-mask {
  position: absolute; inset: 0; background: rgba(0,0,0,0.4);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 20rpx; font-weight: 700;
}

.prod-info {
  flex: 1; padding: 0 24rpx; display: flex; flex-direction: column; justify-content: space-between; min-height: 160rpx;
}
.prod-name { font-size: 28rpx; font-weight: 700; color: #1e293b; line-height: 1.4; }

.info-footer { display: flex; justify-content: space-between; align-items: flex-end; }
.price-box { color: #f43f5e; }
.price-box .symbol { font-size: 20rpx; font-weight: 700; }
.price-box .integer { font-size: 38rpx; font-weight: 800; }
.price-box .decimal { font-size: 24rpx; font-weight: 700; }

/* Qty Selector */
.qty-selector {
  display: flex; align-items: center; background: #f8fafc;
  border-radius: 30rpx; padding: 4rpx; border: 1px solid #f1f5f9;
}
.qty-btn {
  width: 48rpx; height: 48rpx; display: flex; align-items: center; justify-content: center;
  font-size: 32rpx; color: #64748b; font-weight: 600;
}
.qty-val { min-width: 60rpx; text-align: center; font-size: 26rpx; font-weight: 700; color: #1e293b; }
.out-label { font-size: 20rpx; color: #94a3b8; }

/* Remove Action */
.item-actions { padding-left: 10rpx; }
.del-btn {
  width: 44rpx; height: 44rpx; display: flex; align-items: center; justify-content: center;
  color: #cbd5e1; font-size: 24rpx; font-weight: 500;
}

/* Bottom Settlement Bar */
.bottom-bar-wrap {
  position: fixed; bottom: 40rpx; left: 24rpx; right: 24rpx; z-index: 1000;
}
.bottom-glass-pill {
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(25px);
  border: 1px solid rgba(255,255,255,0.5);
  border-radius: 60rpx; padding: 16rpx 24rpx;
  display: flex; align-items: center;
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.08);
}

.all-check-area { 
  display: flex; align-items: center; gap: 12rpx; padding: 0 20rpx;
  border-right: 1px solid rgba(0,0,0,0.05);
}
.all-check-label { font-size: 24rpx; color: #64748b; font-weight: 700; }

.price-summary {
  flex: 1; display: flex; flex-direction: column; align-items: flex-end; padding-right: 30rpx;
}
.total-row { display: flex; align-items: baseline; }
.total-label { font-size: 24rpx; color: #1e293b; font-weight: 700; }
.total-price { color: #f43f5e; }
.total-price .symbol { font-size: 24rpx; font-weight: 700; }
.total-price .integer { font-size: 44rpx; font-weight: 800; }
.total-price .decimal { font-size: 28rpx; font-weight: 700; }
.checked-count { font-size: 20rpx; color: #94a3b8; font-weight: 600; margin-top: 2rpx; }

/* Checkout Button Beautification */
.checkout-btn {
  height: 90rpx; padding: 0 50rpx;
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
  border-radius: 45rpx; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 28rpx; font-weight: 800;
  position: relative; overflow: hidden;
  box-shadow: 0 10rpx 20rpx rgba(59, 130, 246, 0.25);
  transition: all 0.2s;
}
.checkout-btn:active { transform: scale(0.96); opacity: 0.9; }
.checkout-btn.disabled {
  background: #e2e8f0; color: #94a3b8; box-shadow: none; pointer-events: none;
}
.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 30%, rgba(255,255,255,0.15) 50%, transparent 70%);
  animation: shimmer 3s infinite;
}
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.list-bottom-spacer { height: 200rpx; }
.text-ellipsis-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
</style>
