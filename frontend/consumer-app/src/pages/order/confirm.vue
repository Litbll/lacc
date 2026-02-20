<template>
  <view class="confirm-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <view class="content-wrap">
      <view class="page-title-sect">
        <text class="p-title">确认您的订单</text>
        <view class="delivery-hint">
          <text class="dh-icon">🛸</text>
          <text class="dh-text">由低空冷链无人机极速配送</text>
        </view>
      </view>

      <!-- Address Card -->
      <view class="glass-card address-sect" @tap="chooseAddress">
        <view class="a-icon">📍</view>
        <view class="a-info" v-if="address">
          <view class="a-top">
            <text class="a-name">{{ address.name }}</text>
            <text class="a-phone">{{ address.phone }}</text>
          </view>
          <text class="a-detail">{{ address.province }}{{ address.city }}{{ address.district }}{{ address.detail }}</text>
        </view>
        <view class="a-info" v-else>
          <text class="a-placeholder">请选择您的配送降落位点</text>
        </view>
        <text class="a-arrow">›</text>
      </view>

      <!-- Scheduling -->
      <view class="section-card">
        <view class="s-head">
          <text class="s-title">理想配送时段</text>
        </view>
        <scroll-view scroll-x class="slot-scroll" show-scrollbar="false">
          <view class="slot-list">
            <view
              v-for="slot in slots"
              :key="slot.id"
              class="slot-glass"
              :class="{ active: selectedSlot === slot.id, disabled: slot.remaining <= 0 }"
              @tap="slot.remaining > 0 && (selectedSlot = slot.id)"
            >
              <text class="st-time">{{ formatSlotTime(slot) }}</text>
              <text class="st-status" v-if="slot.remaining > 0">
                可约 {{ slot.remaining > 3 ? '充足' : '告急' }}
              </text>
              <text class="st-status" v-else>约满</text>
            </view>
          </view>
        </scroll-view>
      </view>

      <!-- Items List -->
      <view class="section-card">
        <view class="s-head">
          <text class="s-title">新鲜清单 ({{ totalQty }}件)</text>
        </view>
        <view class="item-list">
          <view v-for="item in items" :key="item.product_id" class="product-row">
            <view class="p-img-wrap">
              <image :src="item.image_url || '/static/placeholder.png'" class="p-img" mode="aspectFill" />
            </view>
            <view class="p-content">
              <text class="p-name">{{ item.name }}</text>
              <view class="p-bottom">
                <text class="p-price">¥{{ item.unit_price.toFixed(2) }}</text>
                <text class="p-num">x {{ item.quantity }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <!-- Fees & Summary -->
      <view class="glass-card bill-sect">
        <view class="bill-row">
          <text class="b-lab">商品金额</text>
          <text class="b-val">¥{{ itemsTotal.toFixed(2) }}</text>
        </view>
        <view class="bill-row">
          <text class="b-lab">冷链物流 (无人机)</text>
          <text class="b-val free">¥{{ deliveryFee.toFixed(2) }}</text>
        </view>
        <view class="bill-row note-row">
          <text class="b-lab">订单备注</text>
          <input v-model="notes" placeholder="口味、配送偏好等" class="b-input" placeholder-class="p-class" />
        </view>
        <view class="bill-total">
          <text class="total-lab">实付预估</text>
          <view class="total-val">
            <text class="symbol">¥</text>
            <text class="num">{{ finalTotal.toFixed(2) }}</text>
          </view>
        </view>
      </view>

      <view class="safe-area-bottom"></view>
    </view>

    <!-- Bottom Action -->
    <view class="bottom-action-glass">
      <view class="price-info">
        <text class="p-lab">应付</text>
        <text class="p-sym">¥</text>
        <text class="p-val">{{ finalTotal.toFixed(2) }}</text>
      </view>
      <view class="submit-btn" :class="{ loading: submitting }" @tap="submitOrder">
        <text v-if="!submitting">立即支付</text>
        <text v-else>正在匹配航路...</text>
        <view class="btn-shimmer" v-if="!submitting"></view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onShow, onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const items = ref<any[]>([])
const address = ref<any>(null)
const slots = ref<any[]>([])
const selectedSlot = ref<number | null>(null)
const notes = ref('')
const submitting = ref(false)
const deliveryFee = ref(5.0)
const statusBarHeight = ref(44)

const itemsTotal = computed(() => items.value.reduce((sum, i) => sum + i.unit_price * i.quantity, 0))
const totalQty = computed(() => items.value.reduce((sum, i) => sum + i.quantity, 0))
const finalTotal = computed(() => itemsTotal.value + deliveryFee.value)

onLoad(() => {
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
})

onMounted(async () => {
  const raw = uni.getStorageSync('checkout_items')
  if (raw) items.value = JSON.parse(raw)

  // Load default address
  try {
    const res: any = await request({ url: '/addresses' })
    const addrs = res?.data || []
    address.value = addrs.find((a: any) => a.is_default === 'Y' || a.is_default === '1') || addrs[0] || null
  } catch {}

  // Load slots
    const formatDateKey = (d: Date) => {
      const year = d.getFullYear()
      const month = String(d.getMonth() + 1).padStart(2, '0')
      const day = String(d.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    }

    let targetDate = new Date()
    let dateStr = formatDateKey(targetDate)
    let res: any = await request({ url: `/appointments/available?date=${dateStr}` })
    let allSlots = res?.data?.slots || []
    
    // Filter out past slots
    const now = new Date()
    slots.value = allSlots.filter((s: any) => new Date(s.end_time) > now)

    // If no slots today, try tomorrow
    if (slots.value.length === 0) {
      targetDate.setDate(targetDate.getDate() + 1)
      dateStr = formatDateKey(targetDate)
      res = await request({ url: `/appointments/available?date=${dateStr}` })
      slots.value = res?.data?.slots || []
    }

    const recommended = slots.value.find((s: any) => s.recommended === 'Y' && s.remaining > 0)
    if (recommended) selectedSlot.value = recommended.id
    else {
      const first = slots.value.find((s: any) => s.remaining > 0)
      if (first) selectedSlot.value = first.id
    }
})

onShow(() => {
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
  if (!selectedSlot.value) {
    uni.showToast({ title: '请选择配送时段', icon: 'none' })
    return
  }
  submitting.value = true
  try {
    const orderData = {
      address_id: address.value.id,
      appointment_slot_id: Number(selectedSlot.value),
      notes: notes.value || '',
      items: items.value.map((i) => ({
        product_id: i.product_id,
        quantity: i.quantity,
      })),
      cold_chain_type: 'standard',
      payment_method: 'online',
    }
    const res: any = await request({
      url: '/orders/create',
      method: 'POST',
      data: orderData,
    })
    const orderId = res?.data?.id || res?.data?.order_id
    uni.removeStorageSync('checkout_items')
    uni.redirectTo({ url: `/pages/order/detail?id=${orderId}&pay=1` })
  } catch {
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.confirm-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
  padding: 0 32rpx 240rpx;
}

.page-title-sect { padding: 40rpx 0 50rpx; }
.p-title { font-size: 44rpx; font-weight: 800; color: #1e293b; display: block; }

.delivery-hint {
  margin-top: 16rpx; display: flex; align-items: center; gap: 10rpx;
  background: rgba(59, 130, 246, 0.05); padding: 12rpx 24rpx; border-radius: 40rpx; align-self: flex-start;
  width: fit-content;
}
.dh-icon { font-size: 24rpx; }
.dh-text { font-size: 22rpx; color: #3b82f6; font-weight: 700; }

.glass-card {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 40rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  position: relative; overflow: hidden;
}
.glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}

/* Address */
.address-sect { display: flex; align-items: center; gap: 24rpx; }
.a-icon { width: 80rpx; height: 80rpx; background: rgba(241,245,249,0.5); backdrop-filter: blur(8px); border-radius: 24rpx; display: flex; align-items: center; justify-content: center; font-size: 40rpx; border: 1px solid rgba(255,255,255,0.4); }
.a-info { flex: 1; }
.a-top { display: flex; align-items: baseline; gap: 16rpx; }
.a-name { font-size: 32rpx; font-weight: 800; color: #1e293b; }
.a-phone { font-size: 24rpx; color: #94a3b8; font-weight: 600; }
.a-detail { font-size: 26rpx; color: #64748b; margin-top: 8rpx; display: block; line-height: 1.5; }
.a-placeholder { font-size: 28rpx; color: #cbd5e1; font-weight: 600; }
.a-arrow { font-size: 36rpx; color: #cbd5e1; }

.section-card { margin-bottom: 32rpx; }
.s-head { margin-bottom: 20rpx; padding-left: 8rpx; }
.s-title { font-size: 30rpx; font-weight: 800; color: #334155; }

/* Slots */
.slot-scroll { margin: 0 -32rpx; width: calc(100% + 64rpx); }
.slot-list { padding: 0 32rpx; display: flex; gap: 20rpx; }
.slot-glass {
  flex-shrink: 0; min-width: 200rpx; padding: 24rpx 32rpx; border-radius: 24rpx;
  background: rgba(255,255,255,0.45); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255,255,255,0.5); text-align: center;
  transition: all 0.2s;
}
.slot-glass:active { transform: scale(0.97); }
.slot-glass.active { border-color: rgba(59,130,246,0.4); background: rgba(239,246,255,0.6); box-shadow: 0 10rpx 30rpx rgba(59, 130, 246, 0.1), 0 0 0 2rpx rgba(59,130,246,0.1); }
.slot-glass.disabled { opacity: 0.4; pointer-events: none; filter: grayscale(0.5); }
.st-time { font-size: 28rpx; font-weight: 800; color: #1e293b; display: block; }
.st-status { font-size: 20rpx; color: #94a3b8; margin-top: 8rpx; display: block; font-weight: 700; }
.slot-glass.active .st-time { color: #3b82f6; }
.slot-glass.active .st-status { color: #3b82f6; opacity: 0.7; }

/* Items */
.item-list { background: rgba(255,255,255,0.4); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border-radius: 36rpx; padding: 10rpx 30rpx; border: 1px solid rgba(255,255,255,0.5); }
.product-row { display: flex; align-items: center; padding: 30rpx 0; border-bottom: 1px solid #f8fafc; }
.product-row:last-child { border-bottom: none; }
.p-img-wrap { width: 110rpx; height: 110rpx; border-radius: 20rpx; overflow: hidden; background: #f8fafc; flex-shrink: 0; }
.p-img { width: 100%; height: 100%; }
.p-content { flex: 1; margin-left: 24rpx; }
.p-name { font-size: 28rpx; font-weight: 700; color: #334155; display: block; }
.p-bottom { display: flex; justify-content: space-between; align-items: center; margin-top: 16rpx; }
.p-price { font-size: 28rpx; font-weight: 800; color: #1e293b; }
.p-num { font-size: 24rpx; color: #94a3b8; font-weight: 600; }

/* Bill */
.bill-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 30rpx; }
.b-lab { font-size: 26rpx; color: #64748b; font-weight: 600; }
.b-val { font-size: 28rpx; color: #1e293b; font-weight: 700; }
.b-val.free { color: #10b981; }
.note-row { margin-top: 20rpx; border-top: 1px solid #f8fafc; padding-top: 30rpx; }
.b-input { flex: 1; margin-left: 40rpx; text-align: right; font-size: 26rpx; height: 40rpx; font-weight: 600; color: #1e293b; }
.p-class { color: #cbd5e1; font-weight: 500; font-size: 24rpx; }

.bill-total { border-top: 1px solid #f1f5f9; padding-top: 30rpx; display: flex; justify-content: flex-end; align-items: baseline; gap: 20rpx; }
.total-lab { font-size: 24rpx; color: #94a3b8; font-weight: 700; }
.total-val { display: flex; align-items: baseline; }
.total-val .symbol { font-size: 24rpx; color: #1e293b; font-weight: 800; }
.total-val .num { font-size: 44rpx; color: #1e293b; font-weight: 900; }

/* Bottom Action */
.bottom-action-glass {
  position: fixed; bottom: 40rpx; left: 32rpx; right: 32rpx;
  height: 120rpx;
  background: rgba(30, 41, 59, 0.85);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  border-radius: 60rpx; display: flex; align-items: center; justify-content: space-between;
  padding: 0 10rpx 0 50rpx; z-index: 100;
  box-shadow: 0 20rpx 40rpx rgba(15, 23, 42, 0.25);
  border: 1px solid rgba(255,255,255,0.08);
  position: relative; overflow: hidden;
}
.bottom-action-glass::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 1rpx;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
}
.price-info { display: flex; align-items: baseline; gap: 8rpx; }
.price-info .p-lab { font-size: 24rpx; color: rgba(255,255,255,0.5); font-weight: 700; }
.price-info .p-sym { font-size: 24rpx; color: #fff; font-weight: 800; }
.price-info .p-val { font-size: 44rpx; color: #fff; font-weight: 900; }

.submit-btn {
  height: 100rpx; width: 280rpx; border-radius: 100rpx !important;
  background: rgba(59, 130, 246, 0.75);
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 30rpx; font-weight: 800;
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,0.4);
  transition: all 0.3s var(--lg-bezier);
  box-shadow: 0 12rpx 32rpx rgba(59, 130, 246, 0.25);
}
.submit-btn:active {
  transform: scale(0.97);
}
.submit-btn.loading { opacity: 0.8; }
.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,0.15) 50%, transparent 65%);
  animation: shimmer 4s infinite ease-in-out;
}
@keyframes shimmer {
  0% { transform: translateX(-150%) skewX(-20deg); }
  100% { transform: translateX(150%) skewX(-20deg); }
}

.safe-area-bottom { height: 100rpx; }
</style>
