<template>
  <view class="coupon-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Header Glass Tabs -->
    <view class="header-glass">
      <view class="main-tabs">
        <view class="tab" :class="{ active: tab === 'available' }" @tap="switchMain('available')">
          <text>领券中心</text>
          <view class="t-line" v-if="tab === 'available'"></view>
        </view>
        <view class="tab" :class="{ active: tab === 'mine' }" @tap="switchMain('mine')">
          <text>我的卡券</text>
          <view class="t-line" v-if="tab === 'mine'"></view>
        </view>
      </view>
    </view>

    <scroll-view 
      scroll-y 
      class="coupon-scroll" 
      refresher-enabled 
      :refresher-triggered="refreshing" 
      @refresherrefresh="onRefresh"
      show-scrollbar="false"
    >
      <!-- Sub-tabs for "Mine" -->
      <view class="sub-tabs-row" v-if="tab === 'mine'">
        <view 
          v-for="s in ['unused', 'used', 'expired']" 
          :key="s"
          class="sub-tab" 
          :class="{ active: mineStatus === s }"
          @tap="switchMine(s)"
        >
          <text>{{ subTabText(s) }}</text>
        </view>
      </view>

      <view class="list-wrap">
        <view v-if="tab === 'available'">
          <view v-for="c in available" :key="c.id" class="ticket-glass-card claimable">
            <view class="ticket-left">
              <view class="price-wrap">
                <text class="sym">¥</text>
                <text class="val">{{ c.value }}</text>
              </view>
              <text class="min-spend">满{{ c.min_spend }}可用</text>
            </view>
            <view class="ticket-divider">
              <view class="hole top"></view>
              <view class="dot-line"></view>
              <view class="hole bottom"></view>
            </view>
            <view class="ticket-right">
              <view class="name-sect">
                <text class="c-name">{{ c.name }}</text>
                <text class="c-time">{{ c.end_at ? '截止 ' + c.end_at.substring(0, 10) : '长期有效' }}</text>
              </view>
              <view class="c-btn" @tap="claimCoupon(c.id)">立即领取</view>
            </view>
          </view>
        </view>

        <view v-if="tab === 'mine'">
          <view v-for="c in mine" :key="c.id" class="ticket-glass-card" :class="mineStatus">
            <view class="ticket-left">
              <view class="price-wrap">
                <text class="sym">¥</text>
                <text class="val">{{ c.value || c.coupon_value }}</text>
              </view>
              <text class="min-spend">满{{ c.min_spend || 0 }}可用</text>
            </view>
            <view class="ticket-divider">
              <view class="hole top"></view>
              <view class="dot-line"></view>
              <view class="hole bottom"></view>
            </view>
            <view class="ticket-right">
              <view class="name-sect">
                <text class="c-name">{{ c.name || c.coupon_name || '会员专属券' }}</text>
                <text class="c-time">{{ c.expires_at ? '截止 ' + c.expires_at.substring(0, 10) : '长期有效' }}</text>
              </view>
              <view class="v-status" v-if="mineStatus !== 'unused'">
                <image v-if="mineStatus==='used'" src="/static/placeholder.png" class="status-stamp" />
                <text class="status-txt">{{ mineStatus === 'used' ? '已使用' : '已过期' }}</text>
              </view>
            </view>
          </view>
        </view>

        <!-- Empty State -->
        <view class="empty-glass" v-if="isEmpty">
          <text class="e-icon">🎫</text>
          <text class="e-text">暂时没有可用的优惠券</text>
        </view>

        <view class="bottom-spacer"></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { request } from '../../utils/request'

const tab = ref('available')
const available = ref<any[]>([])
const mine = ref<any[]>([])
const mineStatus = ref('unused')
const refreshing = ref(false)
const statusBarHeight = ref(44)

const isEmpty = computed(() => (tab.value === 'available' ? !available.value.length : !mine.value.length))

onMounted(() => {
  uni.getSystemInfo({ success: (i) => { statusBarHeight.value = i.statusBarHeight || 44 } })
  load()
})

async function load() {
  if (tab.value === 'available') await loadAvailable()
  else await loadMine()
  refreshing.value = false
}

function onRefresh() {
  refreshing.value = true
  load()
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

function switchMain(t: string) {
  tab.value = t
  load()
}

function switchMine(s: string) {
  mineStatus.value = s
  loadMine()
}

function subTabText(s: string) {
  const m: any = { unused: '可使用', used: '已核销', expired: '已失效' }
  return m[s] || s
}

async function claimCoupon(templateId: number) {
  try {
    await request({ url: `/coupons/${templateId}/claim`, method: 'POST' })
    uni.showToast({ title: '收至卡包', icon: 'success' })
    loadAvailable()
  } catch {}
}
</script>

<style scoped>
.coupon-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
}

.header-glass {
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(28px); -webkit-backdrop-filter: blur(28px);
  position: sticky; top: 0; z-index: 100;
  border-bottom: 1px solid rgba(255,255,255,0.5);
}
.main-tabs { display: flex; padding: 0 40rpx; }
.tab { flex: 1; text-align: center; padding: 32rpx 0; position: relative; }
.tab text { font-size: 30rpx; font-weight: 700; color: #64748b; }
.tab.active text { color: #3b82f6; }
.t-line {
  position: absolute; bottom: 0; left: 30%; right: 30%;
  height: 6rpx; background: linear-gradient(90deg, #3b82f6, #6366f1); border-radius: 3rpx;
  box-shadow: 0 4rpx 10rpx rgba(59, 130, 246, 0.4);
}

.coupon-scroll { height: calc(100vh - 120rpx); }

.sub-tabs-row { display: flex; gap: 20rpx; padding: 32rpx 32rpx 10rpx; }
.sub-tab {
  padding: 10rpx 24rpx;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  border-radius: 30rpx;
  border: 1px solid rgba(255,255,255,0.4);
  transition: all 0.2s;
}
.sub-tab text { font-size: 22rpx; color: #94a3b8; font-weight: 700; }
.sub-tab.active { 
  background: rgba(59, 130, 246, 0.75); border-color: transparent; 
  box-shadow: 0 8rpx 20rpx rgba(59, 130, 246, 0.25);
  color: #fff;
  border-radius: 100rpx !important;
}
.sub-tab.active text { color: #fff; }

.list-wrap { padding: 32rpx; }

/* Ticket Card */
.ticket-glass-card {
  display: flex; height: 180rpx; margin-bottom: 24rpx;
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 28rpx; overflow: hidden;
  border: 1px solid rgba(255,255,255,0.6);
  box-shadow: 0 10rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.6);
  transition: all 0.2s;
}
.ticket-glass-card:active { transform: scale(0.98); }

.ticket-left {
  width: 200rpx; background: rgba(59, 130, 246, 0.82);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  color: #fff; flex-shrink: 0;
}
.price-wrap { display: flex; align-items: baseline; }
.price-wrap .sym { font-size: 24rpx; font-weight: 800; }
.price-wrap .val { font-size: 56rpx; font-weight: 900; }
.min-spend { font-size: 18rpx; font-weight: 700; opacity: 0.8; margin-top: 4rpx; }

.ticket-divider {
  width: 40rpx; position: relative;
  background: rgba(255,255,255,0.55);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.hole {
  position: absolute; width: 30rpx; height: 30rpx;
  background: linear-gradient(145deg, #e8edf5, #dce3ed);
  border-radius: 50%; left: 5rpx;
}
.hole.top { top: -15rpx; box-shadow: inset 0 -4rpx 4rpx rgba(100,120,160,0.04); }
.hole.bottom { bottom: -15rpx; box-shadow: inset 0 4rpx 4rpx rgba(100,120,160,0.04); }
.dot-line { border-left: 2rpx dashed rgba(200,210,230,0.4); height: 70%; }

.ticket-right { flex: 1; padding: 20rpx 32rpx; display: flex; justify-content: space-between; align-items: center; }
.name-sect { flex: 1; }
.c-name { font-size: 28rpx; font-weight: 800; color: #1e293b; display: block; }
.c-time { font-size: 20rpx; color: #94a3b8; margin-top: 8rpx; display: block; font-weight: 600; }

.c-btn {
  padding: 12rpx 24rpx;
  background: rgba(239,246,255,0.6);
  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  color: #3b82f6;
  border-radius: 30rpx; font-size: 22rpx; font-weight: 800;
  border: 1px solid rgba(59, 130, 246, 0.1);
  transition: all 0.2s;
}
.c-btn:active { box-shadow: 0 0 16rpx rgba(59, 130, 246, 0.3); }

/* States */
.ticket-glass-card.used, .ticket-glass-card.expired { opacity: 0.5; filter: grayscale(1); }
.ticket-glass-card.used .ticket-left, .ticket-glass-card.expired .ticket-left { background: #94a3b8; }

.v-status { position: relative; }
.status-stamp { width: 80rpx; height: 80rpx; opacity: 0.1; position: absolute; right: -10rpx; top: -40rpx; }
.status-txt { font-size: 20rpx; color: #cbd5e1; font-weight: 800; border: 2rpx solid #cbd5e1; padding: 4rpx 12rpx; border-radius: 8rpx; transform: rotate(-15deg); display: block; }

/* Empty */
.empty-glass { padding-top: 200rpx; display: flex; flex-direction: column; align-items: center; }
.e-icon { font-size: 100rpx; opacity: 0.1; }
.e-text { font-size: 24rpx; color: #94a3b8; margin-top: 20rpx; font-weight: 600; }

.bottom-spacer { height: 100rpx; }
</style>
