<template>
  <view class="confirm-page page-container">
    <!-- Address -->
    <view class="card address-card" @tap="chooseAddress">
      <view v-if="address" class="address-info">
        <view class="flex-between">
          <text class="text-bold">{{ address.name }}</text>
          <text class="text-sm text-secondary">{{ address.phone }}</text>
        </view>
        <text class="text-sm text-secondary mt-sm">{{ address.city }} {{ address.district }} {{ address.detail }}</text>
      </view>
      <view v-else class="address-placeholder">
        <text class="text-secondary">📍 请选择收货地址</text>
      </view>
      <text class="menu-arrow">›</text>
    </view>

    <!-- Appointment Slot -->
    <view class="card">
      <text class="card-label">🕐 配送时段</text>
      <scroll-view scroll-x :show-scrollbar="false" class="slot-scroll">
        <view class="slot-list">
          <view
            v-for="slot in slots"
            :key="slot.id"
            class="slot-item"
            :class="{ active: selectedSlot === slot.id, disabled: slot.remaining <= 0 }"
            @tap="slot.remaining > 0 && (selectedSlot = slot.id)"
          >
            <text class="slot-time">{{ formatSlotTime(slot) }}</text>
            <text class="slot-remain text-sm" :class="{ 'text-danger': slot.remaining <= 3 }">
              {{ slot.remaining > 0 ? `剩余${slot.remaining}` : '已满' }}
            </text>
          </view>
        </view>
      </scroll-view>
    </view>

    <!-- Items -->
    <view class="card">
      <text class="card-label">🛒 商品清单</text>
      <view v-for="item in items" :key="item.product_id" class="item-row">
        <image :src="item.image_url || '/static/placeholder.png'" class="item-img" mode="aspectFill" />
        <view class="item-info">
          <text class="text-ellipsis">{{ item.name }}</text>
          <view class="flex-between mt-sm">
            <text class="price-sm">{{ item.unit_price.toFixed(2) }}</text>
            <text class="text-sm text-secondary">×{{ item.quantity }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- Notes -->
    <view class="card">
      <text class="card-label">📝 备注</text>
      <input v-model="notes" placeholder="选填，如需备注请输入" class="notes-input" />
    </view>

    <!-- Summary -->
    <view class="card">
      <view class="summary-row"><text>商品总额</text><text>¥{{ itemsTotal.toFixed(2) }}</text></view>
      <view class="summary-row"><text>运费</text><text>¥{{ deliveryFee.toFixed(2) }}</text></view>
      <view class="divider" style="margin:12rpx 0;"></view>
      <view class="summary-row total-row">
        <text class="text-bold">实付金额</text>
        <text class="price" style="font-size:40rpx;">{{ finalTotal.toFixed(2) }}</text>
      </view>
    </view>

    <!-- Submit -->
    <view style="height:140rpx;"></view>
    <view class="bottom-bar">
      <view class="flex-1 flex items-end" style="flex-direction:column;align-items:flex-end;">
        <text class="text-sm text-secondary">共{{ totalQty }}件</text>
        <view class="flex items-center">
          <text>合计：</text>
          <text class="price" style="font-size:36rpx;">{{ finalTotal.toFixed(2) }}</text>
        </view>
      </view>
      <button
        class="btn btn-primary ml-sm"
        style="width:220rpx;"
        :loading="submitting"
        @tap="submitOrder"
      >提交订单</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const items = ref<any[]>([])
const address = ref<any>(null)
const slots = ref<any[]>([])
const selectedSlot = ref<number | null>(null)
const notes = ref('')
const submitting = ref(false)
const deliveryFee = ref(5.0)

const itemsTotal = computed(() => items.value.reduce((sum, i) => sum + i.unit_price * i.quantity, 0))
const totalQty = computed(() => items.value.reduce((sum, i) => sum + i.quantity, 0))
const finalTotal = computed(() => itemsTotal.value + deliveryFee.value)

onMounted(async () => {
  // Load items from storage
  const raw = uni.getStorageSync('checkout_items')
  if (raw) items.value = JSON.parse(raw)

  // Load default address
  try {
    const res: any = await request({ url: '/addresses' })
    const addrs = res?.data || []
    address.value = addrs.find((a: any) => a.is_default === 'Y' || a.is_default === '1') || addrs[0] || null
  } catch {}

  // Load slots
  try {
    const today = new Date().toISOString().substring(0, 10)
    const res: any = await request({ url: `/appointments/available?date=${today}` })
    slots.value = res?.data || []
    const recommended = slots.value.find((s: any) => s.recommended === 'Y' && s.remaining > 0)
    if (recommended) selectedSlot.value = recommended.id
    else {
      const first = slots.value.find((s: any) => s.remaining > 0)
      if (first) selectedSlot.value = first.id
    }
  } catch {}
})

onShow(() => {
  // Check if address was selected from address list page
  const selected = uni.getStorageSync('selected_address')
  if (selected) {
    address.value = JSON.parse(selected)
    uni.removeStorageSync('selected_address')
  }
})

function formatSlotTime(slot: any) {
  const st = slot.start_time?.substring(11, 16) || ''
  const et = slot.end_time?.substring(11, 16) || ''
  return `${st}-${et}`
}

function chooseAddress() {
  uni.navigateTo({ url: '/pages/address/list?select=1' })
}

async function submitOrder() {
  if (submitting.value) return
  if (!address.value) {
    uni.showToast({ title: '请选择收货地址', icon: 'none' })
    return
  }
  if (!items.value.length) {
    uni.showToast({ title: '请选择商品', icon: 'none' })
    return
  }

  submitting.value = true
  try {
    const orderData = {
      address_id: address.value.id,
      appointment_slot_id: selectedSlot.value,
      notes: notes.value || '',
      items: items.value.map((i) => ({
        product_id: i.product_id,
        quantity: i.quantity,
      })),
    }
    const res: any = await request({
      url: '/orders/create',
      method: 'POST',
      data: orderData,
    })
    const orderId = res?.data?.id || res?.data?.order_id
    uni.removeStorageSync('checkout_items')
    // Navigate to order detail (with payment prompt)
    uni.redirectTo({ url: `/pages/order/detail?id=${orderId}&pay=1` })
  } catch {
    // Error handled by request.ts
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.confirm-page { background: var(--color-bg); }

.address-card { display: flex; align-items: center; }
.address-info { flex: 1; }
.address-placeholder { flex: 1; padding: 20rpx 0; }
.menu-arrow { font-size: 28rpx; color: var(--color-text-light); margin-left: 12rpx; }

.card-label { display: block; font-size: 28rpx; font-weight: 600; margin-bottom: 16rpx; }

.slot-scroll { margin-top: 8rpx; }
.slot-list { display: flex; white-space: nowrap; }
.slot-item {
  flex-shrink: 0; padding: 16rpx 24rpx;
  margin-right: 12rpx;
  border: 2rpx solid var(--color-border);
  border-radius: 12rpx;
  text-align: center;
}
.slot-item.active { border-color: var(--color-primary); background: #F0F4F8; }
.slot-item.disabled { opacity: 0.5; }
.slot-time { display: block; font-size: 26rpx; font-weight: 500; }
.slot-remain { display: block; margin-top: 4rpx; }

.item-row { display: flex; align-items: center; padding: 12rpx 0; border-bottom: 1rpx solid var(--color-divider); }
.item-row:last-child { border-bottom: none; }
.item-img { width: 120rpx; height: 120rpx; border-radius: 12rpx; margin-right: 16rpx; flex-shrink: 0; }
.item-info { flex: 1; }

.notes-input { height: 72rpx; font-size: 28rpx; background: var(--color-bg); border-radius: 12rpx; padding: 0 20rpx; }

.summary-row { display: flex; justify-content: space-between; margin-bottom: 8rpx; font-size: 28rpx; }
.total-row { margin-bottom: 0; }
</style>
