<template>
  <view class="member-page">
    <!-- VIP Card -->
    <view class="vip-card" v-if="membership">
      <view class="vip-top">
        <text class="vip-emoji">{{ tierEmoji }}</text>
        <view>
          <text class="vip-tier">{{ membership.tier_name || tierLabel }}</text>
          <text class="vip-points">积分: {{ membership.points || 0 }}</text>
        </view>
      </view>
      <view class="vip-progress">
        <view class="progress-bar">
          <view class="progress-fill" :style="{ width: progressPercent + '%' }"></view>
        </view>
        <text class="progress-text text-sm">
          季度消费 ¥{{ (membership.quarter_spend || 0).toFixed(0) }}
          <text v-if="nextThreshold"> / ¥{{ nextThreshold.toFixed(0) }}</text>
        </text>
      </view>
    </view>

    <!-- Tier Comparison -->
    <view class="card" v-if="tiers.length">
      <text class="text-bold text-lg mb-md" style="display:block;">📊 等级权益</text>
      <view class="tier-grid">
        <view v-for="t in tiers" :key="t.id" class="tier-card" :class="{ 'tier-current': t.code === membership?.tier }">
          <text class="tier-emoji">{{ getTierEmoji(t.level) }}</text>
          <text class="tier-name">{{ t.name }}</text>
          <text class="tier-threshold text-sm text-secondary">¥{{ t.quarter_spend_threshold }} / 季度</text>
        </view>
      </view>
    </view>

    <!-- Skeleton -->
    <view class="page-container" v-if="!membership">
      <view class="skeleton" style="width:100%;height:240rpx;border-radius:24rpx;margin-bottom:24rpx;"></view>
      <view class="skeleton" style="width:100%;height:300rpx;border-radius:16rpx;"></view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { request } from '../../utils/request'

const membership = ref<any>(null)
const tiers = ref<any[]>([])

const tierEmojis: Record<number, string> = { 1: '🥉', 2: '🥈', 3: '🥇', 4: '💎' }
const tierLabels: Record<string, string> = {
  tier_1: '普通会员', tier_2: '银卡会员', tier_3: '金卡会员', tier_4: '钻石会员',
}

const tierEmoji = computed(() => {
  const level = membership.value?.tier_level || 1
  return tierEmojis[level] || '🥉'
})

const tierLabel = computed(() => tierLabels[membership.value?.tier] || '普通会员')

const nextThreshold = computed(() => {
  if (!membership.value || !tiers.value.length) return null
  const currentLevel = membership.value.tier_level || 1
  const next = tiers.value.find((t: any) => t.level === currentLevel + 1)
  return next ? next.quarter_spend_threshold : null
})

const progressPercent = computed(() => {
  if (!membership.value || !nextThreshold.value) return 100
  const spend = membership.value.quarter_spend || 0
  return Math.min(100, (spend / nextThreshold.value) * 100)
})

function getTierEmoji(level: number) { return tierEmojis[level] || '🥉' }

onMounted(async () => {
  try {
    const [mRes, tRes] = await Promise.all([
      request({ url: '/memberships/me' }),
      request({ url: '/memberships/tiers' }),
    ])
    membership.value = (mRes as any)?.data
    tiers.value = (tRes as any)?.data || []
  } catch {}
})
</script>

<style scoped>
.member-page { min-height: 100vh; background: var(--color-bg); padding: 16rpx; }

.vip-card {
  background: linear-gradient(135deg, #2C3E50 0%, #4A6741 50%, #C8A165 100%);
  border-radius: 24rpx; padding: 40rpx 32rpx;
  color: #FFF; margin-bottom: 24rpx;
  box-shadow: 0 8rpx 40rpx rgba(44, 62, 80, 0.3);
}
.vip-top { display: flex; align-items: center; margin-bottom: 24rpx; }
.vip-emoji { font-size: 56rpx; margin-right: 20rpx; }
.vip-tier { display: block; font-size: 34rpx; font-weight: 700; }
.vip-points { display: block; font-size: 24rpx; color: rgba(255,255,255,0.8); margin-top: 4rpx; }

.progress-bar {
  height: 12rpx; background: rgba(255,255,255,0.2);
  border-radius: 6rpx; overflow: hidden;
}
.progress-fill {
  height: 100%; background: linear-gradient(90deg, #C8A165, #E8D5A8);
  border-radius: 6rpx; transition: width 0.5s ease;
}
.progress-text { display: block; margin-top: 8rpx; color: rgba(255,255,255,0.7); }

.tier-grid { display: flex; gap: 12rpx; }
.tier-card {
  flex: 1; display: flex; flex-direction: column;
  align-items: center; padding: 20rpx 8rpx;
  background: var(--color-bg); border-radius: 16rpx;
  border: 2rpx solid transparent;
}
.tier-current { border-color: var(--color-accent); background: #FFFBF0; }
.tier-emoji { font-size: 40rpx; margin-bottom: 8rpx; }
.tier-name { font-size: 24rpx; font-weight: 600; }
.tier-threshold { margin-top: 4rpx; }
</style>
