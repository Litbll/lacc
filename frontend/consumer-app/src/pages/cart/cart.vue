<template>
  <view class="cart-page lg-page">
    <!-- 0. Mesh Background -->
    <view class="lg-mesh-bg">
      <view class="lg-mesh-blob blob-1"></view>
      <view class="lg-mesh-blob blob-2"></view>
      <view class="lg-mesh-blob blob-3"></view>
      <view class="lg-mesh-blob blob-4"></view>
    </view>

    <view class="nav-placeholder" :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="page-title">
      <text class="t-text">购物车</text>
      <view class="t-dot"></view>
    </view>

    <!-- Empty State -->
    <view class="empty-state" v-if="!cartStore.loading && !cartStore.items.length">
      <view class="empty-icon-box lg-card">
        <text class="empty-emoji">🛒</text>
      </view>
      <text class="empty-text">您的购物车空空如也</text>
      <view class="lg-btn lg-btn-primary go-shop-btn" @tap="goShopping">去选购新鲜好物</view>
    </view>

    <!-- Cart Items List -->
    <scroll-view scroll-y class="cart-scroll" v-else show-scrollbar="false">
      <view class="cart-list">
        <view
          v-for="item in cartStore.items"
          :key="item.product_id"
          class="lg-card cart-item-card"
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
                <view class="qty-btn" @tap.stop="decreaseQty(item)">
                  <text>−</text>
                </view>
                <text class="qty-val">{{ item.quantity }}</text>
                <view class="qty-btn" @tap.stop="increaseQty(item)">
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

    <!-- Bottom Settlement Bar (Vibrant Glass) -->
    <view class="bottom-bar-wrap" v-if="cartStore.items.length">
      <view class="bottom-glass-pill lg-card-vibrant lg-card">
        <!-- Select All Section -->
        <view class="all-check-area" @tap="cartStore.toggleAll()">
          <view class="custom-checkbox sm" :class="{ checked: cartStore.allChecked }">
            <text class="check-icon" v-if="cartStore.allChecked">✓</text>
          </view>
          <text class="all-check-label">全选</text>
        </view>

        <!-- Price Section -->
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

        <!-- Checkout Button -->
        <view 
          class="lg-btn lg-btn-primary checkout-btn" 
          :class="{ disabled: !cartStore.checkedCount }" 
          @tap="goCheckout"
        >
          <text>去结算</text>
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
}

.page-title {
  padding: 20rpx 48rpx;
  display: flex; align-items: center; gap: 12rpx;
  position: relative; z-index: 10;
}
.t-text { font-size: 38rpx; font-weight: 900; color: #1e293b; letter-spacing: 1rpx; }
.t-dot { width: 12rpx; height: 12rpx; background: #3b82f6; border-radius: 50%; box-shadow: 0 0 16rpx rgba(59,130,246,0.5); }

/* Empty State */
.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-top: 200rpx;
  position: relative; z-index: 10;
}
.empty-icon-box {
  width: 220rpx; height: 220rpx;
  display: flex; align-items: center; justify-content: center;
  margin-bottom: 48rpx;
}
.empty-emoji { font-size: 110rpx; opacity: 0.8; }
.empty-text { font-size: 28rpx; color: #94a3b8; font-weight: 700; margin-bottom: 64rpx; }
.go-shop-btn { padding: 0 80rpx; }

/* Scrollable List */
.cart-scroll { flex: 1; overflow: hidden; position: relative; z-index: 15; }
.cart-list { padding: 12rpx 32rpx; }

.cart-item-card {
  display: flex; align-items: center;
  padding: 28rpx; margin-bottom: 24rpx;
}
.item-disabled { opacity: 0.6; filter: grayscale(0.4); }

/* Custom Checkbox */
.check-area { padding-right: 24rpx; }
.custom-checkbox {
  width: 44rpx; height: 44rpx;
  border: 1px solid rgba(100,120,160,0.2); border-radius: 50%;
  background: rgba(255,255,255,0.4);
  display: flex; align-items: center; justify-content: center;
  transition: all 0.3s var(--lg-bezier);
}
.custom-checkbox.sm { width: 38rpx; height: 38rpx; }
.custom-checkbox.checked {
  background: linear-gradient(135deg, #3b82f6, #6366f1);
  border-color: transparent;
  box-shadow: 0 8rpx 16rpx rgba(59, 130, 246, 0.4);
  transform: scale(1.1);
}
.check-icon { color: #fff; font-size: 26rpx; font-weight: 900; }

/* Product Details */
.prod-img-wrap {
  width: 170rpx; height: 170rpx; border-radius: 24rpx;
  overflow: hidden; flex-shrink: 0; position: relative;
  background: #f1f5f9;
}
.prod-img { width: 100%; height: 100%; }
.stock-mask {
  position: absolute; inset: 0;
  background: rgba(0,0,0,0.3);
  backdrop-filter: blur(4px);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 22rpx; font-weight: 800;
}

.prod-info {
  flex: 1; padding: 0 24rpx; display: flex; flex-direction: column; justify-content: space-between; min-height: 170rpx;
}
.prod-name { font-size: 28rpx; font-weight: 800; color: #1e293b; line-height: 1.5; }

.info-footer { display: flex; justify-content: space-between; align-items: flex-end; }
.price-box { color: #f43f5e; }
.price-box .symbol { font-size: 22rpx; font-weight: 800; }
.price-box .integer { font-size: 40rpx; font-weight: 900; }
.price-box .decimal { font-size: 26rpx; font-weight: 800; }

/* Qty Selector */
.qty-selector {
  display: flex; align-items: center;
  background: rgba(248,250,252,0.8);
  border-radius: 32rpx; padding: 2rpx;
  border: 1px solid rgba(100,120,160,0.08);
}
.qty-btn {
  width: 56rpx; height: 56rpx; display: flex; align-items: center; justify-content: center;
  font-size: 36rpx; color: #64748b; font-weight: 700;
}
.qty-btn:active { background: rgba(59,130,246,0.1); color: #3b82f6; border-radius: 50%; }
.qty-val { min-width: 64rpx; text-align: center; font-size: 28rpx; font-weight: 800; color: #1e293b; }
.out-label { font-size: 22rpx; color: #94a3b8; font-weight: 600; }

/* Remove Action */
.item-actions { padding-left: 8rpx; }
.del-btn {
  width: 48rpx; height: 48rpx; display: flex; align-items: center; justify-content: center;
  color: #cbd5e1; font-size: 26rpx;
}
.del-btn:active { color: #f43f5e; transform: scale(1.2) rotate(90deg); }

/* Bottom Settlement Bar */
.bottom-bar-wrap {
  position: fixed; bottom: calc(env(safe-area-inset-bottom) + 140rpx);
  left: 32rpx; right: 32rpx; z-index: 1000;
}
.bottom-glass-pill {
  border-radius: 56rpx; padding: 14rpx 14rpx 14rpx 32rpx;
  display: flex; align-items: center;
}

.all-check-area {
  display: flex; align-items: center; gap: 14rpx; padding-right: 28rpx;
  border-right: 1px solid rgba(100,120,160,0.1);
}
.all-check-label { font-size: 26rpx; color: #475569; font-weight: 800; }

.price-summary {
  flex: 1; display: flex; flex-direction: column; align-items: flex-end; padding-right: 28rpx;
}
.total-row { display: flex; align-items: baseline; }
.total-label { font-size: 26rpx; color: #1e293b; font-weight: 800; }
.total-price { color: #f43f5e; }
.total-price .symbol { font-size: 26rpx; font-weight: 900; }
.total-price .integer { font-size: 46rpx; font-weight: 900; }
.total-price .decimal { font-size: 30rpx; font-weight: 800; }
.checked-count { font-size: 22rpx; color: #94a3b8; font-weight: 700; margin-top: 2rpx; }

.checkout-btn {
  height: 96rpx; padding: 0 56rpx; border-radius: 48rpx;
}
.checkout-btn.disabled { opacity: 0.4; pointer-events: none; filter: grayscale(1); }

.list-bottom-spacer { height: 260rpx; }
.text-ellipsis-2 { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; line-clamp: 2; }
</style>
