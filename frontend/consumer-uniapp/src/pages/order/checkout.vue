<template>
  <view class="container fade-in">
    <!-- Shipping Address -->
    <LaccCard glass margin="20rpx 20rpx 30rpx">
      <view class="address-box">
        <uni-icons type="location-filled" color="#6366f1" size="24"></uni-icons>
        <view class="address-info">
          <text class="name">王先生 138****8888</text>
          <text class="addr">济南市历下区中润世纪中心 A座 12层</text>
        </view>
        <uni-icons type="right" color="#94a3b8" size="16"></uni-icons>
      </view>
    </LaccCard>

    <!-- Appointment & Cold Chain (CORE) -->
    <view class="section-title">配送与温控定制</view>
    
    <LaccCard padding="false" margin="0 20rpx 30rpx">
      <view class="setting-item">
        <view class="label">
          <uni-icons type="calendar" size="18" color="#6366f1"></uni-icons>
          <text>预计送达时间</text>
        </view>
        <view class="info-group">
          <view class="label">配送时段</view>
          <view class="value" @click="showTimePicker = true">
            <text>{{ deliveryTime || '请选择配送时间' }}</text>
            <uni-icons type="right" size="14" color="#cbd5e1"></uni-icons>
          </view>
        </view>
      </view>
      
      <view class="setting-item no-border">
        <view class="label">
          <uni-icons type="snow" size="18" color="#6366f1"></uni-icons>
          <text>温控模式</text>
        </view>
        <view class="val flex-row">
          <view 
            v-for="m in tempModes" 
            :key="m.val" 
            class="mode-tag"
            :class="{ active: coldChainMode === m.val }"
            @click="coldChainMode = m.val"
          >
            {{ m.label }}
          </view>
        </view>
      </view>
    </LaccCard>

    <!-- Order Summary -->
    <LaccCard margin="0 20rpx">
      <view class="goods-list">
        <view class="goods-item" v-for="item in orderItems" :key="item.product.id">
          <image class="g-img" :src="item.product.image_url || '/static/logo.png'" mode="aspectFill"></image>
          <view class="g-info">
            <text class="name">{{ item.product.name }}</text>
            <text class="spec">x {{ item.quantity }}</text>
            <text class="price">¥{{ item.product.price }}</text>
          </view>
        </view>
      </view>
      <view class="divider"></view>
      
      <view class="fee-row">
        <text>商品总额</text>
        <text>¥{{ productTotal.toFixed(2) }}</text>
      </view>
      <view class="fee-row">
        <text>无人机配送费</text>
        <text>¥{{ droneFee.toFixed(2) }}</text>
      </view>
      <view class="fee-row total">
        <text>待支付金额</text>
        <text class="price">¥{{ totalAmount.toFixed(2) }}</text>
      </view>
    </LaccCard>

    <!-- Payment Bar -->
    <view class="payment-bar glass" :style="{ bottom: safeAreaBottom + 'rpx' }">
      <view class="total-info">
        <text class="label">合计：</text>
        <text class="price">¥{{ totalAmount.toFixed(2) }}</text>
      </view>
      <view class="pay-btn" @click="submitOrder">立即支付</view>
    </view>
    
    <view class="safe-area"></view>

    <!-- Time Picker Mock -->
    <view class="picker-overlay" v-if="showTimePicker" @click="showTimePicker = false">
      <view class="picker-pane" @click.stop>
        <view class="pan-header">
          <text>选择配送时段</text>
          <uni-icons type="closeempty" size="20" @click="showTimePicker = false"></uni-icons>
        </view>
        <view class="time-list">
          <view 
            v-for="t in timeSlots" 
            :key="t" 
            class="time-item"
            :class="{ active: deliveryTime === t }"
            @click="selectTime(t)"
          >
            {{ t }} (推荐)
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import LaccCard from '@/components/LaccCard.vue';
import { getSelectedItems, getTotalPrice, clearCart } from '@/utils/cart';
import { createOrder } from '@/api/order';
import { useSystemInfo } from '@/hooks/useSystemInfo';

const { safeAreaBottom } = useSystemInfo();

const showTimePicker = ref(false);
const deliveryTime = ref('');
const coldChainMode = ref('FRESH');

// Mock Address
const address = ref({
  name: '张三',
  phone: '138****0000',
  detail: '山东省济南市历下区舜华路 1000 号'
});

const remark = ref('');
const loading = ref(false);

const orderItems = ref<any[]>([]);

const productTotal = computed(() => {
  return orderItems.value.reduce((total, item) => total + item.product.price * item.quantity, 0);
});

const droneFee = ref(12);
const totalAmount = computed(() => productTotal.value + droneFee.value);

const tempModes = [
  { label: '保鲜 (2-8℃)', val: 'FRESH' },
  { label: '冷冻 (< -18℃)', val: 'FROZEN' }
];

const timeSlots = ['今天 14:00 - 15:00', '今天 15:00 - 16:00', '今天 16:00 - 17:00'];

onMounted(() => {
  // Load selected items from cart
  const items = getSelectedItems();
  if (items.length === 0) {
    uni.showToast({ title: '未选择商品', icon: 'none' });
    setTimeout(() => uni.navigateBack(), 1500);
    return;
  }
  orderItems.value = items;
});

function selectTime(t: string) {
  deliveryTime.value = t;
  showTimePicker.value = false;
}

async function submitOrder() {
  if (!deliveryTime.value) {
    uni.showToast({ title: '请选择配送时段', icon: 'none' });
    return;
  }
  if (loading.value) return;
  
  loading.value = true;
  uni.showLoading({ title: '订单提交中...' });

  try {
    const orderData = {
      address_id: 1, // Mock ID, should be dynamic
      items: orderItems.value.map(item => ({
        product_id: item.product.id,
        quantity: item.quantity,
        price: item.product.price
      })),
      cold_chain_mode: coldChainMode.value,
      remark: remark.value,
      delivery_time: deliveryTime.value,
      total_amount: totalAmount.value
    };

    const res = await createOrder(orderData);
    
    // Clear cart (in real world only clear bought items)
    clearCart();
    
    uni.hideLoading();
    uni.showToast({ title: '下单成功', icon: 'success' });
    
    setTimeout(() => {
      // Redirect to order detail or list
      uni.redirectTo({ url: `/pages/order/detail?id=${res.id}` });
      // uni.switchTab({ url: '/pages/user/user' });
    }, 1500);
    
  } catch (error) {
    uni.hideLoading();
    console.error('Submit order failed:', error);
    uni.showToast({ title: '下单失败，请重试', icon: 'none' });
  } finally {
    loading.value = false;
  }
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
  padding-bottom: 140rpx;
}

.address-box {
  display: flex;
  align-items: center;
  gap: 20rpx;
  
  .address-info {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8rpx;
    .name { font-size: 30rpx; font-weight: 700; color: $text-main; }
    .addr { font-size: 24rpx; color: $text-muted; }
  }
}

.section-title {
  padding: 0 40rpx 20rpx;
  font-size: 28rpx;
  font-weight: 800;
  color: $text-main;
}

.setting-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 30rpx;
  border-bottom: 1px solid #f1f5f9;

  &.no-border { border-bottom: none; }

  .label {
    display: flex;
    align-items: center;
    gap: 12rpx;
    font-size: 26rpx;
    color: #475569;
  }

  .val {
    font-size: 26rpx;
    color: $text-muted;
    display: flex;
    align-items: center;
    gap: 10rpx;
    
    .highlight { color: $primary; font-weight: 700; }
  }
}

.mode-tag {
  padding: 8rpx 24rpx;
  background: #f1f5f9;
  border-radius: 99rpx;
  font-size: 22rpx;
  margin-left: 12rpx;
  border: 1px solid transparent;

  &.active {
    background: rgba($primary, 0.1);
    color: $primary;
    border-color: $primary;
  }
}

.goods-summary {
  display: flex;
  gap: 24rpx;
  
  .goods-img {
    width: 140rpx;
    height: 140rpx;
    background: #fee2e2;
    border-radius: 16rpx;
  }
  
  .goods-info {
    flex: 1;
    .g-name { font-size: 28rpx; font-weight: 700; display: block; }
    .g-spec { font-size: 22rpx; color: $text-muted; margin-top: 8rpx; display: block; }
    .g-price {
      margin-top: 20rpx;
      display: flex;
      justify-content: space-between;
      color: $text-main;
      font-weight: 700;
      .num { font-weight: normal; color: $text-muted; }
    }
  }
}

.divider { height: 1px; background: #f1f5f9; margin: 30rpx 0; }

.fee-row {
  display: flex;
  justify-content: space-between;
  font-size: 24rpx;
  color: $text-muted;
  margin-bottom: 16rpx;
  
  &.total {
    margin-top: 20rpx;
    font-size: 28rpx;
    color: $text-main;
    font-weight: 800;
    .price { color: $primary; }
  }
}

.payment-bar {
  position: fixed;
  bottom: 40rpx;
  left: 30rpx;
  right: 30rpx;
  height: 110rpx;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 55rpx;
  padding: 0 40rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 10px 40px rgba(0,0,0,0.1);
  z-index: 100;

  .total-info {
    .label { font-size: 24rpx; color: $text-muted; }
    .price { font-size: 36rpx; font-weight: 800; color: $primary; }
  }

  .pay-btn {
    padding: 16rpx 60rpx;
    background: $primary;
    color: #fff;
    border-radius: 40rpx;
    font-size: 28rpx;
    font-weight: 700;
  }
}

.picker-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  z-index: 200;
  display: flex;
  align-items: flex-end;
}

.picker-pane {
  width: 100%;
  background: #fff;
  border-radius: 40rpx 40rpx 0 0;
  padding: 40rpx;
  animation: slideUp 0.3s ease-out;

  .pan-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 40rpx;
    text { font-size: 32rpx; font-weight: 800; }
  }
}

.time-list {
  .time-item {
    padding: 30rpx;
    background: #f8fafc;
    border-radius: 20rpx;
    margin-bottom: 20rpx;
    font-size: 28rpx;
    text-align: center;
    border: 1px solid transparent;

    &.active {
      background: rgba($primary, 0.1);
      color: $primary;
      border-color: $primary;
      font-weight: 700;
    }
  }
}

@keyframes slideUp {
  from { transform: translateY(100%); }
  to { transform: translateY(0); }
}

.safe-area { 
  height: 40rpx; 
  @include safe-bottom;
}
</style>
