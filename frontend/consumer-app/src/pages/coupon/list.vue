<template>
  <view class="coupon-page">
    <!-- Tabs -->
    <view class="coupon-tabs">
      <text class="coupon-tab" :class="{ active: tab === 'available' }" @tap="tab = 'available'; load()">可领取</text>
      <text class="coupon-tab" :class="{ active: tab === 'mine' }" @tap="tab = 'mine'; load()">我的</text>
    </view>

    <scroll-view scroll-y class="coupon-scroll" refresher-enabled :refresher-triggered="refreshing" @refresherrefresh="refreshing = true; load()">
      <!-- Available -->
      <view v-if="tab === 'available'">
        <view v-for="c in available" :key="c.id" class="coupon-card card">
          <view class="coupon-left">
            <text class="coupon-value">¥{{ c.value }}</text>
            <text class="coupon-min">满{{ c.min_spend }}可用</text>
          </view>
          <view class="coupon-right">
            <text class="coupon-name">{{ c.name }}</text>
            <text class="coupon-period text-sm text-secondary">
              {{ c.end_at ? '截止 ' + c.end_at.substring(0, 10) : '长期有效' }}
            </text>
            <button class="btn btn-accent btn-sm claim-btn" @tap="claimCoupon(c.id)">立即领取</button>
          </view>
        </view>
        <view class="empty-state" v-if="!available.length">
          <text style="font-size:64rpx;">🏷️</text>
          <text class="empty-text">暂无可领取优惠券</text>
        </view>
      </view>

      <!-- Mine -->
      <view v-if="tab === 'mine'">
        <view class="mine-tabs">
          <text class="mine-tab" :class="{ active: mineStatus === 'unused' }" @tap="mineStatus = 'unused'; loadMine()">未使用</text>
          <text class="mine-tab" :class="{ active: mineStatus === 'used' }" @tap="mineStatus = 'used'; loadMine()">已使用</text>
          <text class="mine-tab" :class="{ active: mineStatus === 'expired' }" @tap="mineStatus = 'expired'; loadMine()">已过期</text>
        </view>
        <view v-for="c in mine" :key="c.id" class="coupon-card card" :class="{ 'coupon-used': mineStatus !== 'unused' }">
          <view class="coupon-left">
            <text class="coupon-value">¥{{ c.value || c.coupon_value }}</text>
            <text class="coupon-min">满{{ c.min_spend || 0 }}可用</text>
          </view>
          <view class="coupon-right">
            <text class="coupon-name">{{ c.name || c.coupon_name || '优惠券' }}</text>
            <text class="coupon-period text-sm text-secondary">
              {{ c.expires_at ? '截止 ' + c.expires_at.substring(0, 10) : '长期有效' }}
            </text>
          </view>
        </view>
        <view class="empty-state" v-if="!mine.length">
          <text style="font-size:64rpx;">🏷️</text>
          <text class="empty-text">暂无优惠券</text>
        </view>
      </view>
      <view style="height:20rpx;"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { request } from '../../utils/request'

const tab = ref('available')
const available = ref<any[]>([])
const mine = ref<any[]>([])
const mineStatus = ref('unused')
const refreshing = ref(false)

onMounted(load)

async function load() {
  if (tab.value === 'available') await loadAvailable()
  else await loadMine()
  refreshing.value = false
}

async function loadAvailable() {
  try {
    const res: any = await request({ url: '/coupons/available' })
    available.value = res?.data || []
  } catch {}
}

async function loadMine() {
  try {
    const res: any = await request({ url: `/coupons/mine?status=${mineStatus.value}` })
    mine.value = res?.data || []
  } catch {}
}

async function claimCoupon(templateId: number) {
  try {
    await request({ url: `/coupons/${templateId}/claim`, method: 'POST' })
    uni.showToast({ title: '领取成功 🎉', icon: 'success' })
    loadAvailable()
  } catch {}
}
</script>

<style scoped>
.coupon-page { min-height: 100vh; background: var(--color-bg); }

.coupon-tabs {
  display: flex; background: var(--color-card);
  position: sticky; top: 0; z-index: 50;
}
.coupon-tab {
  flex: 1; text-align: center; padding: 24rpx 0;
  font-size: 28rpx; color: var(--color-text-secondary);
  border-bottom: 4rpx solid transparent;
}
.coupon-tab.active { color: var(--color-primary); font-weight: 600; border-bottom-color: var(--color-primary); }

.coupon-scroll { height: calc(100vh - 80rpx); padding: 16rpx; }

.coupon-card { display: flex; overflow: hidden; padding: 0; }
.coupon-used { opacity: 0.5; }

.coupon-left {
  width: 200rpx; display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  background: linear-gradient(135deg, #C8A165, #D4B47A);
  padding: 24rpx; flex-shrink: 0;
}
.coupon-value { font-size: 44rpx; font-weight: 700; color: #FFF; }
.coupon-min { font-size: 20rpx; color: rgba(255,255,255,0.8); margin-top: 4rpx; }

.coupon-right {
  flex: 1; padding: 20rpx 24rpx;
  display: flex; flex-direction: column;
  justify-content: center;
}
.coupon-name { font-size: 28rpx; font-weight: 600; margin-bottom: 4rpx; }
.claim-btn { margin-top: 8rpx; align-self: flex-start; }

.mine-tabs { display: flex; padding: 0 0 16rpx; }
.mine-tab {
  padding: 8rpx 24rpx; margin-right: 12rpx;
  font-size: 24rpx; border-radius: 24rpx;
  background: var(--color-card); color: var(--color-text-secondary);
}
.mine-tab.active { background: var(--color-primary); color: #fff; font-weight: 600; }
</style>
