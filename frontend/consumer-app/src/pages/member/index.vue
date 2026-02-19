<template>
  <view class="member-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>

    <!-- Premium VIP Card -->
    <view class="vip-container" v-if="membership">
      <view class="vip-card-glass">
        <view class="card-bg-glow"></view>
        <view class="card-header">
          <view class="left">
            <text class="tier-icon">{{ tierEmoji }}</text>
            <view class="tier-info">
              <text class="tier-name">{{ membership.tier_name || tierLabel }}</text>
              <text class="member-id">NO. {{ (10000 + (membership.id || 888)).toString().slice(1) }}</text>
            </view>
          </view>
          <view class="points-badge">
            <text class="p-val">{{ membership.points || 0 }}</text>
            <text class="p-lab">可用积分</text>
          </view>
        </view>

        <view class="card-body">
          <view class="growth-box">
            <view class="progress-bar-wrap">
              <view class="progress-fill" :style="{ width: progressPercent + '%' }">
                <view class="fill-light"></view>
              </view>
            </view>
            <view class="progress-details">
              <text class="cur-val">季度消费 ¥{{ (membership.quarter_spend || 0).toFixed(0) }}</text>
              <text class="next-val" v-if="nextThreshold">距离升级还需 ¥{{ (nextThreshold - (membership.quarter_spend || 0)).toFixed(0) }}</text>
              <text class="next-val" v-else>已登顶顶级会员</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- Benefits Section -->
    <view class="section-wrap" v-if="tiers.length">
      <view class="section-title">
        <text class="t-bar"></text>
        <text>等级特权体系</text>
      </view>

      <view class="tier-scroll-wrap">
        <scroll-view scroll-x class="tier-scroll" show-scrollbar="false">
          <view 
            v-for="t in sortedTiers" 
            :key="t.id" 
            class="tier-glass-card" 
            :class="{ active: t.code === membership?.tier }"
          >
            <view class="t-head">
              <text class="t-emoji">{{ getTierEmoji(t.level) }}</text>
              <text class="t-name">{{ t.name }}</text>
            </view>
            <view class="t-divider"></view>
            <view class="t-perks">
              <text class="p-item">· 无人机优先配送</text>
              <text class="p-item">· 积分{{ t.level > 1 ? t.level : '1.0' }}倍增长</text>
              <text class="p-item">· 专属客服直连</text>
            </view>
            <view class="t-foot">
              <text>季度门槛 ¥{{ t.quarter_spend_threshold }}</text>
            </view>
          </view>
        </scroll-view>
      </view>
    </view>

    <!-- Point Missions (Placeholder for more content) -->
    <view class="section-wrap">
      <view class="section-title">
        <text class="t-bar"></text>
        <text>积分加速任务</text>
      </view>
      <view class="mission-card-list">
        <view class="mission-item-glass">
          <view class="m-icon">🎯</view>
          <view class="m-content">
            <text class="m-title">每日签送点</text>
            <text class="m-desc">活跃用户专属，最高领50分</text>
          </view>
          <view class="m-btn">去完成</view>
        </view>
        <view class="mission-item-glass mt-sm">
          <view class="m-icon">🛒</view>
          <view class="m-content">
            <text class="m-title">购物返还</text>
            <text class="m-desc">每满 ¥100 返 10 积分</text>
          </view>
          <view class="m-status">进行中</view>
        </view>
      </view>
    </view>

    <view class="page-bottom-spacer"></view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { request } from '../../utils/request'

const membership = ref<any>(null)
const tiers = ref<any[]>([])
const statusBarHeight = ref(44)

const tierEmojis: Record<number, string> = { 1: '🥉', 2: '🥈', 3: '🥇', 4: '💎' }
const tierLabels: Record<string, string> = {
  tier_1: '白银会员', tier_2: '黄金会员', tier_3: '铂金会员', tier_4: '钻石会员',
}

const tierEmoji = computed(() => {
  const level = membership.value?.tier_level || 1
  return tierEmojis[level] || '🥉'
})

const tierLabel = computed(() => tierLabels[membership.value?.tier] || '白银会员')

const sortedTiers = computed(() => {
  return [...tiers.value].sort((a, b) => a.level - b.level)
})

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
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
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
.member-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
}

.vip-container { padding: 40rpx 32rpx; }
.vip-card-glass {
  position: relative;
  height: 380rpx;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  border-radius: 44rpx;
  padding: 48rpx;
  overflow: hidden;
  box-shadow: 0 40rpx 80rpx rgba(30, 41, 59, 0.25);
  display: flex; flex-direction: column; justify-content: space-between;
  border: 1px solid rgba(255,255,255,0.06);
}
.card-bg-glow {
  position: absolute; top: -100rpx; right: -100rpx;
  width: 400rpx; height: 400rpx;
  background: radial-gradient(circle, rgba(200, 161, 101, 0.2) 0%, transparent 70%);
  z-index: 1;
  animation: glow-drift 8s infinite alternate ease-in-out;
}
@keyframes glow-drift {
  0% { transform: translate(0, 0) scale(1); opacity: 0.5; }
  100% { transform: translate(-30rpx, 30rpx) scale(1.2); opacity: 0.8; }
}

.card-header { position: relative; z-index: 2; display: flex; justify-content: space-between; align-items: flex-start; }
.card-header .left { display: flex; align-items: center; gap: 24rpx; }
.tier-icon { font-size: 80rpx; }
.tier-name { font-size: 40rpx; font-weight: 800; color: #fff; display: block; }
.member-id { font-size: 20rpx; color: rgba(255,255,255,0.4); margin-top: 8rpx; display: block; font-family: monospace; }

.points-badge { text-align: right; }
.p-val { font-size: 48rpx; font-weight: 800; color: #fbbf24; display: block; text-shadow: 0 0 20rpx rgba(251, 191, 36, 0.3); }
.p-lab { font-size: 20rpx; color: rgba(255,255,255,0.5); font-weight: 700; margin-top: 4rpx; display: block; }

.card-body { position: relative; z-index: 2; }
.progress-bar-wrap {
  height: 12rpx; background: rgba(255,255,255,0.1);
  border-radius: 6rpx; overflow: hidden;
}
.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #fbbf24, #f59e0b);
  border-radius: 6rpx; position: relative;
  transition: width 0.8s ease-out;
  box-shadow: 0 0 12rpx rgba(251, 191, 36, 0.4);
}
.fill-light {
  position: absolute; inset: 0;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
  animation: move-light 3s infinite linear;
}
@keyframes move-light {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.progress-details { display: flex; justify-content: space-between; margin-top: 16rpx; }
.cur-val { font-size: 22rpx; color: #fff; font-weight: 600; }
.next-val { font-size: 22rpx; color: rgba(255,255,255,0.4); font-weight: 500; }

/* Sections */
.section-wrap { padding: 40rpx 32rpx 0; }
.section-title { display: flex; align-items: center; gap: 16rpx; margin-bottom: 30rpx; }
.t-bar {
  width: 8rpx; height: 32rpx;
  background: linear-gradient(180deg, #3b82f6, #6366f1);
  border-radius: 4rpx;
  box-shadow: 0 0 10rpx rgba(59, 130, 246, 0.3);
}
.section-title text { font-size: 32rpx; font-weight: 800; color: #1e293b; }

.tier-scroll-wrap { margin: 0 -32rpx; }
.tier-scroll { white-space: nowrap; padding: 0 32rpx 30rpx; }
.tier-glass-card {
  display: inline-block; width: 340rpx;
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 32rpx; padding: 32rpx; margin-right: 24rpx;
  box-shadow: 0 10rpx 30rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.6);
  border: 1px solid rgba(255,255,255,0.5);
  vertical-align: top;
  transition: all 0.3s;
  position: relative; overflow: hidden;
}
.tier-glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}
.tier-glass-card.active {
  border-color: rgba(251, 191, 36, 0.4);
  background: rgba(255,252,240,0.5);
  transform: translateY(-10rpx);
  box-shadow: 0 20rpx 40rpx rgba(251, 191, 36, 0.1),
              0 0 0 2rpx rgba(251, 191, 36, 0.1);
}

.t-head { display: flex; align-items: center; gap: 20rpx; }
.t-emoji { font-size: 40rpx; }
.t-name { font-size: 28rpx; font-weight: 800; color: #1e293b; }
.t-divider { height: 1px; background: rgba(200,210,230,0.3); margin: 24rpx 0; }
.t-perks { display: flex; flex-direction: column; gap: 12rpx; }
.p-item { font-size: 22rpx; color: #64748b; font-weight: 500; }
.t-foot { margin-top: 30rpx; font-size: 20rpx; color: #94a3b8; font-weight: 700; }

/* Missions */
.mission-card-list { padding-bottom: 40rpx; }
.mission-item-glass {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 28rpx; padding: 32rpx;
  display: flex; align-items: center; gap: 24rpx;
  box-shadow: 0 4rpx 20rpx rgba(100,120,160,0.04);
  border: 1px solid rgba(255,255,255,0.5);
  transition: all 0.2s;
  position: relative; overflow: hidden;
}
.mission-item-glass::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 1rpx;
  background: linear-gradient(90deg, transparent 10%, rgba(255,255,255,0.8) 50%, transparent 90%);
}
.m-icon { font-size: 48rpx; }
.m-content { flex: 1; }
.m-title { font-size: 28rpx; font-weight: 800; color: #334155; display: block; }
.m-desc { font-size: 22rpx; color: #94a3b8; margin-top: 4rpx; display: block; }
.m-btn {
  padding: 12rpx 28rpx;
  background: rgba(239,246,255,0.6);
  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  color: #3b82f6; 
  font-size: 22rpx; font-weight: 800; border-radius: 30rpx;
  border: 1px solid rgba(59, 130, 246, 0.1);
  transition: all 0.2s;
}
.m-btn:active { box-shadow: 0 0 16rpx rgba(59, 130, 246, 0.3); }
.m-status { font-size: 22rpx; color: #cbd5e1; font-weight: 700; padding: 0 20rpx; }

.mt-sm { margin-top: 20rpx; }
.page-bottom-spacer { height: 100rpx; }
</style>
