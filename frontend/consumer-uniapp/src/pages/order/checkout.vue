<template>
  <view class="container fade-in">
    <!-- Header Navigation -->
    <view class="custom-header" :style="{ paddingTop: statusBarHeight + 'px' }">
      <view class="header-inner">
        <view class="back-btn" @click="goBack">
          <uni-icons type="left" size="22" color="#1e1b4b"></uni-icons>
        </view>
        <text class="page-title">确认订单</text>
        <view class="header-spacer"></view>
      </view>
    </view>

    <!-- Shipping Address: Premium Card -->
    <view class="address-section">
      <view class="address-card glass shadow-sm pressable" @click="changeAddress">
        <view class="map-indicator">
          <uni-icons type="location-filled" size="24" color="#6366f1"></uni-icons>
        </view>
        <view class="address-details">
          <view class="user-line">
            <text class="name">{{ selectedAddress?.name || '请选择收货地址' }}</text>
            <text class="phone">{{ selectedAddress?.phone || '' }}</text>
            <view v-if="selectedAddress?.is_default === 'Y'" class="tag-mini">默认</view>
          </view>
          <text class="full-addr">
            {{
              selectedAddress
                ? `${selectedAddress.province}${selectedAddress.city}${selectedAddress.district}${selectedAddress.detail}`
                : '点击选择或新增地址'
            }}
          </text>
        </view>
        <uni-icons type="right" size="14" color="#94a3b8"></uni-icons>
      </view>
    </view>

    <!-- Logistics Settings: Core Logic -->
    <view class="section-container">
      <view class="section-title-row">
        <view class="accent-dot"></view>
        <text class="title">低空冷链定制</text>
      </view>
      
      <view class="settings-card glass shadow-sm">
        <view class="setting-row" @click="showTimePicker = true">
          <view class="s-left">
            <view class="icon-box" style="background: #eef2ff">
              <uni-icons type="calendar-filled" size="18" color="#6366f1"></uni-icons>
            </view>
            <text class="label">配送时间</text>
          </view>
          <view class="s-right">
            <text :class="{ unselected: !deliveryTime }">{{ deliveryTime || '请选择可达时段' }}</text>
            <uni-icons type="right" size="12" color="#cbd5e1"></uni-icons>
          </view>
        </view>
        
        <view class="setting-divider"></view>
        
        <view class="setting-row">
          <view class="s-left">
            <view class="icon-box" style="background: #ecfdf5">
              <uni-icons type="snow-filled" size="18" color="#10b981"></uni-icons>
            </view>
            <text class="label">温控模式</text>
          </view>
          <view class="mode-selector">
            <view 
              v-for="m in tempModes" 
              :key="m.val" 
              class="mode-chip"
              :class="{ active: coldChainMode === m.val }"
              @click="coldChainMode = m.val"
            >
              {{ m.label }}
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- Order Summary List -->
    <view class="section-container">
      <view class="section-title-row">
        <view class="accent-dot"></view>
        <text class="title">商品详情</text>
      </view>
      
      <view class="goods-card glass shadow-sm">
        <view class="goods-list">
          <view class="goods-item" v-for="item in orderItems" :key="item.product.id">
            <view class="g-img-box" :style="{ background: item.product.color || '#f8fafc' }">
              <image v-if="item.product.image_url" class="img" :src="item.product.image_url" mode="aspectFill"></image>
              <text v-else class="emoji">{{ item.product.emoji || '🥚' }}</text>
            </view>
            <view class="g-info">
              <view class="g-top">
                <text class="g-name">{{ item.product.name }}</text>
                <text class="g-qty">x{{ item.quantity }}</text>
              </view>
              <text class="g-spec">全程冷链 · 产地直达</text>
              <view class="g-bottom">
                <view class="g-price">
                  <text class="unit">¥</text>
                  <text class="num">{{ item.product.price }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>
        
        <view class="price-breakdown">
          <view class="p-row">
            <text>商品总额</text>
            <text class="v">¥{{ productTotal.toFixed(2) }}</text>
          </view>
          <view class="p-row">
            <text>无人机运费</text>
            <text class="v">¥{{ droneFee.toFixed(2) }}</text>
          </view>
          <view class="p-row discount">
            <text>新人首单减免</text>
            <text class="v">- ¥{{ droneFee.toFixed(2) }}</text>
          </view>
        </view>
      </view>
    </view>

    <view class="remark-section">
      <view class="remark-box glass shadow-sm">
        <input
          class="r-input"
          v-model="remark"
          placeholder="订单备注（选填）"
          placeholder-style="color: #94a3b8; font-size: 24rpx;"
        />
      </view>
    </view>

    <!-- Checkout Footer: Glassmorphism -->
    <view class="checkout-footer-wrapper">
      <view class="checkout-footer glass">
        <view class="footer-total">
          <text class="label">合计支付</text>
          <view class="total-val">
            <text class="symbol">¥</text>
            <text class="num">{{ (totalAmount - (firstOrderDiscount ? droneFee : 0)).toFixed(2) }}</text>
          </view>
        </view>
        <view class="submit-btn pressable" :class="{ disabled: loading }" @click="submitOrder">
          <text v-if="!loading">立即支付</text>
          <view v-else class="loader"></view>
        </view>
      </view>
    </view>

    <view class="safe-area-pad"></view>

    <!-- Time Picker Modal -->
    <view class="modal-overlay" v-if="showTimePicker" @click="showTimePicker = false">
      <view class="modal-pane glass" @click.stop>
        <view class="pane-header">
          <text class="title">选择配送时间</text>
          <uni-icons type="closeempty" size="20" color="#94a3b8" @click="showTimePicker = false"></uni-icons>
        </view>
        <view class="time-slots">
          <view 
            v-for="t in timeSlots" 
            :key="t.id" 
            class="time-chip"
            :class="{ active: selectedSlotId === t.id }"
            @click="selectTime(t)"
          >
            <text class="t-text">{{ t.label }}</text>
            <view class="recom" v-if="t.isRecommended">推荐</view>
            <view class="recom" v-else>余量 {{ t.remaining }}</view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { onShow } from '@dcloudio/uni-app';
import { getAppConfig } from '@/api/app-config';
import { getSelectedItems, clearCart } from '@/utils/cart';
import { createOrder, getAvailableSlots, type AppointmentSlot } from '@/api/order';
import { useSystemInfo } from '@/hooks/useSystemInfo';
import { getAddressList, type Address } from '@/api/address';

const { statusBarHeight } = useSystemInfo();

const showTimePicker = ref(false);
const deliveryTime = ref('');
const selectedSlotId = ref<number | null>(null);
const coldChainMode = ref<'cold' | 'frozen'>('cold');
const firstOrderDiscount = ref(true);

const selectedAddress = ref<Address | null>(null);

const remark = ref('');
const loading = ref(false);
const orderItems = ref<any[]>([]);

const productTotal = computed(() => {
  return orderItems.value.reduce((total, item) => total + item.product.price * item.quantity, 0);
});

const droneFee = ref(12);
const totalAmount = computed(() => productTotal.value + droneFee.value);

const tempModes = ref<Array<{ label: string; val: 'cold' | 'frozen' }>>([
  { label: '2-8℃', val: 'cold' },
  { label: '≤-18℃', val: 'frozen' },
]);

type SlotOption = AppointmentSlot & { label: string; isRecommended: boolean };
const timeSlots = ref<SlotOption[]>([]);

onMounted(async () => {
  const items = getSelectedItems();
  if (items.length === 0) {
    uni.showToast({ title: '未选商品', icon: 'none' });
    setTimeout(() => uni.navigateBack(), 1500);
    return;
  }
  await loadConfig();
  orderItems.value = items;
  loadDefaultAddress();
  loadSlots();
});

onShow(() => {
  const cached = uni.getStorageSync('checkoutAddress');
  if (cached) {
    selectedAddress.value = cached;
    uni.removeStorageSync('checkoutAddress');
  }
});

async function loadConfig() {
  try {
    const config = await getAppConfig();
    if (config.checkout?.temp_modes?.length) {
      tempModes.value = config.checkout.temp_modes;
      if (!tempModes.value.find((m) => m.val === coldChainMode.value)) {
        coldChainMode.value = tempModes.value[0].val;
      }
    }
  } catch (e) {
    console.error('获取配置失败:', e);
  }
}

function goBack() {
  uni.navigateBack();
}

function changeAddress() {
  uni.navigateTo({
    url: '/pages/user/address-list?select=1',
    events: {
      selectAddress(address: Address) {
        selectedAddress.value = address;
        uni.setStorageSync('checkoutAddress', address);
      },
    },
  });
}

function selectTime(t: SlotOption) {
  selectedSlotId.value = t.id;
  deliveryTime.value = t.label;
  showTimePicker.value = false;
}

async function loadDefaultAddress() {
  try {
    const list = await getAddressList();
    selectedAddress.value = list.find((a) => a.is_default === 'Y') || list[0] || null;
  } catch (e) {
    console.error('地址获取失败:', e);
  }
}

function formatSlotLabel(slot: AppointmentSlot) {
  const s = new Date(slot.start_time);
  const e = new Date(slot.end_time);
  const isToday = (() => {
    const now = new Date();
    return s.getFullYear() === now.getFullYear() && s.getMonth() === now.getMonth() && s.getDate() === now.getDate();
  })();
  const day = isToday ? '' : `${s.getMonth() + 1}${s.getDate()}`;
  const hhmm = (d: Date) => `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  return `${day} ${hhmm(s)} - ${hhmm(e)}`;
}

async function loadSlots() {
  try {
    const res = await getAvailableSlots();
    const slots = Array.isArray(res?.slots) ? res.slots : [];
    timeSlots.value = slots.map((s) => ({
      ...s,
      label: formatSlotLabel(s),
      isRecommended: String(s.recommended || '') === 'Y',
    }));

    const first =
      timeSlots.value.find((s) => s.isRecommended && s.remaining > 0) ||
      timeSlots.value.find((s) => s.remaining > 0);
    if (first) {
      selectedSlotId.value = first.id;
      deliveryTime.value = first.label;
    }
  } catch (e) {
    console.error('时段获取失败:', e);
  }
}

async function submitOrder() {
  if (!selectedAddress.value) {
    uni.showToast({ title: '请选择收货地址', icon: 'none' });
    return;
  }
  if (!selectedSlotId.value) {
    uni.showToast({ title: '请选择配送时段', icon: 'none' });
    return;
  }
  if (loading.value) return;

  loading.value = true;
  uni.showLoading({ title: '提交中...' });

  try {
    const userInfo = uni.getStorageSync('userInfo') || {};
    const userId = Number(userInfo.id || 0);
    if (!userId) {
      uni.showToast({ title: '请先登录', icon: 'none' });
      uni.navigateTo({ url: '/pages/auth/login' });
      return;
    }

    const orderData = {
      user_id: userId,
      items: orderItems.value.map((item) => ({
        product_id: item.product.id,
        quantity: item.quantity,
      })),
      address: {
        name: selectedAddress.value.name,
        phone: selectedAddress.value.phone,
        province: selectedAddress.value.province,
        city: selectedAddress.value.city,
        district: selectedAddress.value.district,
        detail: selectedAddress.value.detail,
      },
      appointment_slot_id: selectedSlotId.value,
      cold_chain_type: coldChainMode.value,
      payment_method: 'online',
      notes: remark.value,
    };

    const res = await createOrder(orderData);

    clearCart();

    uni.hideLoading();
    uni.showToast({ title: '提交成功', icon: 'success' });

    setTimeout(() => {
      uni.redirectTo({ url: `/pages/order/detail?id=${res.id}` });
    }, 1200);
  } catch (error) {
    uni.hideLoading();
    console.error('Submit order failed:', error);
    uni.showToast({ title: '提交失败', icon: 'none' });
  } finally {
    loading.value = false;
  }
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background-color: #f8fafc;
}

.custom-header {
  background: #fff;
  position: sticky;
  top: 0;
  z-index: 100;
  border-bottom: 1px solid rgba(0,0,0,0.02);
  
  .header-inner {
    height: 88rpx;
    display: flex;
    align-items: center;
    padding: 0 40rpx;
    justify-content: space-between;
    .page-title { font-size: 32rpx; font-weight: 800; color: #1e1b4b; }
    .header-spacer { width: 44rpx; }
  }
}

.address-section {
  padding: 32rpx;
}

.address-card {
  padding: 40rpx;
  border-radius: 44rpx;
  display: flex;
  align-items: center;
  gap: 32rpx;

  .map-indicator {
    width: 90rpx;
    height: 90rpx;
    background: #eef2ff;
    border-radius: 30rpx;
    display: grid;
    place-items: center;
  }

  .address-details {
    flex: 1;
    .user-line {
      display: flex;
      align-items: center;
      gap: 16rpx;
      margin-bottom: 8rpx;
      .name { font-size: 32rpx; font-weight: 900; color: #1e1b4b; }
      .phone { font-size: 26rpx; color: #64748b; font-weight: 600; }
      .tag-mini { font-size: 18rpx; background: #6366f1; color: #fff; padding: 2rpx 10rpx; border-radius: 6rpx; font-weight: 700; }
    }
    .full-addr { font-size: 24rpx; color: #94a3b8; font-weight: 600; line-height: 1.4; display: block; }
  }
}

.section-container {
  padding: 0 32rpx 32rpx;
  
  .section-title-row {
    display: flex;
    align-items: center;
    gap: 16rpx;
    padding: 0 10rpx 20rpx;
    .accent-dot { width: 12rpx; height: 12rpx; background: #6366f1; border-radius: 6rpx; }
    .title { font-size: 28rpx; font-weight: 800; color: #1e1b4b; }
  }
}

.settings-card {
  border-radius: 44rpx;
  overflow: hidden;

  .setting-row {
    padding: 32rpx 40rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .s-left {
      display: flex;
      align-items: center;
      gap: 24rpx;
      .icon-box {
        width: 64rpx;
        height: 64rpx;
        border-radius: 18rpx;
        display: grid;
        place-items: center;
      }
      .label { font-size: 26rpx; font-weight: 700; color: #1e1b4b; }
    }
    
    .s-right {
      display: flex;
      align-items: center;
      gap: 12rpx;
      text { font-size: 26rpx; color: #6366f1; font-weight: 800; }
      .unselected { color: #cbd5e1; font-weight: 600; }
    }
  }

  .mode-selector {
    display: flex;
    gap: 16rpx;
    .mode-chip {
      padding: 10rpx 24rpx;
      background: #f1f5f9;
      color: #64748b;
      font-size: 22rpx;
      font-weight: 700;
      border-radius: 12rpx;
      &.active { background: #1e1b4b; color: #fff; box-shadow: 0 4rpx 12rpx rgba(30,27,75,0.2); }
    }
  }

  .setting-divider { height: 2rpx; background: #f1f5f9; margin: 0 40rpx; }
}

.goods-card {
  border-radius: 44rpx;
  padding: 10rpx 0;
  
  .goods-list {
    padding: 20rpx 40rpx;
  }
  
  .goods-item {
    display: flex;
    gap: 24rpx;
    margin-bottom: 32rpx;
    .g-img-box {
      width: 120rpx;
      height: 120rpx;
      border-radius: 24rpx;
      flex-shrink: 0;
      display: grid;
      place-items: center;
      overflow: hidden;
      .img { width: 100%; height: 100%; }
      .emoji { font-size: 56rpx; }
    }
    .g-info {
      flex: 1;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      .g-top {
        display: flex;
        justify-content: space-between;
        .g-name { font-size: 28rpx; font-weight: 800; color: #1e1b4b; flex: 1; }
        .g-qty { font-size: 24rpx; color: #94a3b8; font-weight: 700; }
      }
      .g-spec { font-size: 20rpx; color: #cbd5e1; font-weight: 600; }
      .g-price {
        .unit { font-size: 20rpx; color: #1e1b4b; font-weight: 800; }
        .num { font-size: 30rpx; color: #1e1b4b; font-weight: 900; }
      }
    }
  }
}

.price-breakdown {
  padding: 32rpx 40rpx;
  background: rgba(0,0,0,0.01);
  .p-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 12rpx;
    font-size: 24rpx;
    color: #94a3b8;
    font-weight: 600;
    .v { color: #1e1b4b; font-weight: 800; }
    &.discount { color: #f43f5e; .v { color: #f43f5e; } }
  }
}

.remark-section {
  padding: 0 32rpx 60rpx;
  .remark-box {
    border-radius: 32rpx;
    padding: 24rpx 40rpx;
    .r-input { font-size: 26rpx; color: #1e1b4b; font-weight: 700; height: 60rpx; }
  }
}

.checkout-footer-wrapper {
  position: fixed;
  bottom: 24rpx;
  left: 24rpx;
  right: 24rpx;
  z-index: 1000;
  
  .checkout-footer {
    height: 128rpx;
    padding: 0 12rpx 0 48rpx;
    border-radius: 64rpx;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 24rpx 64rpx rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.4);
    backdrop-filter: blur(16px);
  }
}

.footer-total {
  .label { font-size: 20rpx; color: #94a3b8; font-weight: 700; display: block; }
  .total-val {
    .symbol { font-size: 26rpx; color: #6366f1; font-weight: 800; }
    .num { font-size: 48rpx; color: #6366f1; font-weight: 900; }
  }
}

.submit-btn {
  height: 104rpx;
  padding: 0 64rpx;
  background: #1e1b4b;
  color: #fff;
  border-radius: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  text { font-size: 28rpx; font-weight: 900; letter-spacing: 4rpx; }
  &.disabled { opacity: 0.6; }
}

.loader {
  width: 36rpx;
  height: 36rpx;
  border: 4rpx solid #fff;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.safe-area-pad { height: 160rpx; @include safe-bottom; }

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  z-index: 2000;
  display: flex;
  align-items: flex-end;
}

.modal-pane {
  width: 100%;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(20px);
  border-radius: 60rpx 60rpx 0 0;
  padding: 60rpx 44rpx;
  animation: slideUp 0.35s cubic-bezier(0.18, 0.89, 0.32, 1.15);

  .pane-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 60rpx;
    .title { font-size: 36rpx; font-weight: 900; color: #1e1b4b; }
  }
}

.time-slots {
  .time-chip {
    padding: 32rpx;
    border-radius: 32rpx;
    background: #f1f5f9;
    margin-bottom: 24rpx;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 3rpx solid transparent;
    transition: all 0.2s;

    .t-text { font-size: 28rpx; font-weight: 800; color: #475569; }
    .recom { font-size: 16rpx; font-weight: 800; padding: 4rpx 12rpx; background: #fff; border-radius: 8rpx; color: #94a3b8; }

    &.active {
      background: #fff;
      border-color: #6366f1;
      .t-text { color: #6366f1; }
      .recom { background: #6366f1; color: #fff; }
    }
  }
}

@keyframes slideUp { from { transform: translateY(100%); } to { transform: translateY(0); } }
</style>
