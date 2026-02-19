<template>
  <view class="address-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>
    
    <view class="content-header">
      <text class="page-title">我的收货地址</text>
      <text class="page-subtitle">管理您的智能配送位点</text>
    </view>

    <!-- List Area -->
    <scroll-view scroll-y class="address-scroll" show-scrollbar="false">
      <!-- Empty State -->
      <view class="empty-state" v-if="!loading && !addressList.length">
        <view class="empty-glass">
          <text class="empty-icon">📍</text>
        </view>
        <text class="empty-text">暂时还没有保存的地址</text>
      </view>

      <view class="address-list" v-else>
        <view 
          v-for="item in addressList" 
          :key="item.id" 
          class="glass-card address-item"
          @tap="selectAddress(item)"
        >
          <view class="item-header">
            <view class="name-tag">
              <text class="user-name">{{ item.name }}</text>
              <view class="tag-badge" v-if="item.tag">
                <text>{{ item.tag }}</text>
              </view>
              <view class="default-badge" v-if="item.is_default === 'Y'">
                <text>默认</text>
              </view>
            </view>
            <view class="edit-icon-box" @tap.stop="goEdit(item.id)">
              <text class="edit-icon">✎</text>
            </view>
          </view>
          
          <view class="phone-row">
            <text class="phone-num">{{ formatPhone(item.phone) }}</text>
          </view>
          
          <view class="addr-row">
            <text class="addr-text">{{ item.city }}{{ item.district }}{{ item.detail }}</text>
          </view>

          <!-- Drone Delivery Hint -->
          <view class="drone-hint">
            <text class="dh-icon">🚁</text>
            <text class="dh-text">支持无人机精准降落</text>
          </view>
        </view>
      </view>
      
      <view class="list-bottom-spacer"></view>
    </scroll-view>

    <!-- Floating Action Button -->
    <view class="fab-container">
      <view class="fab-btn" @tap="goAdd">
        <text class="plus">+</text>
        <text>新增收货地址</text>
        <view class="btn-shimmer"></view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const addressList = ref<any[]>([])
const loading = ref(false)
const statusBarHeight = ref(44)
const isSelecting = ref(false)

onLoad((query: any) => {
  isSelecting.value = !!query.select
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
})

onShow(fetchList)

async function fetchList() {
  loading.value = true
  try {
    const res: any = await request({ url: '/addresses' })
    addressList.value = res?.data || []
  } catch (err) {
  } finally {
    loading.value = false
  }
}

function selectAddress(item: any) {
  if (isSelecting.value) {
    uni.setStorageSync('selected_address', JSON.stringify(item))
    uni.navigateBack()
  }
}

function formatPhone(p: string) {
  if (!p) return ''
  return p.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2')
}

function goAdd() { uni.navigateTo({ url: '/pages/address/edit' }) }
function goEdit(id: number) { uni.navigateTo({ url: `/pages/address/edit?id=${id}` }) }
</script>

<style scoped>
.address-page {
  min-height: 100vh;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
}

.content-header { padding: 40rpx 32rpx 30rpx; }
.page-title { font-size: 44rpx; font-weight: 800; color: #1e293b; display: block; }
.page-subtitle { font-size: 24rpx; color: #94a3b8; margin-top: 8rpx; display: block; }

.address-scroll { flex: 1; overflow: hidden; }
.address-list { padding: 0 32rpx; }

.glass-card {
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(20px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  padding: 32rpx;
  margin-bottom: 24rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.02);
  transition: all 0.2s;
}
.glass-card:active { transform: scale(0.98); background: rgba(255,255,255,0.95); }

.item-header { display: flex; justify-content: space-between; align-items: flex-start; }
.name-tag { display: flex; align-items: center; gap: 16rpx; flex-wrap: wrap; }
.user-name { font-size: 32rpx; font-weight: 800; color: #1e293b; }

.tag-badge {
  padding: 4rpx 12rpx; background: rgba(59, 130, 246, 0.1);
  border-radius: 8rpx; color: #3b82f6; font-size: 20rpx; font-weight: 700;
}
.default-badge {
  padding: 4rpx 12rpx; background: linear-gradient(135deg, #f43f5e, #e11d48);
  border-radius: 8rpx; color: #fff; font-size: 20rpx; font-weight: 700;
  box-shadow: 0 4rpx 12rpx rgba(225, 29, 72, 0.2);
}

.edit-icon-box {
  width: 44rpx; height: 44rpx; display: flex; align-items: center; justify-content: center;
  background: #f1f5f9; border-radius: 12rpx;
}
.edit-icon { font-size: 28rpx; color: #94a3b8; }

.phone-row { margin-top: 12rpx; }
.phone-num { font-size: 28rpx; font-weight: 600; color: #64748b; }

.addr-row { margin-top: 16rpx; }
.addr-text { font-size: 26rpx; color: #334155; line-height: 1.6; font-weight: 500; }

.drone-hint {
  margin-top: 24rpx; padding-top: 24rpx; 
  border-top: 1px solid rgba(0,0,0,0.03);
  display: flex; align-items: center; gap: 12rpx;
}
.dh-icon { font-size: 24rpx; opacity: 0.8; }
.dh-text { font-size: 22rpx; color: #3b82f6; font-weight: 700; }

/* Empty State */
.empty-state {
  display: flex; flex-direction: column; align-items: center; padding-top: 200rpx;
}
.empty-glass {
  width: 160rpx; height: 160rpx; border-radius: 50%;
  background: #fff; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 20rpx 40rpx rgba(0,0,0,0.03); margin-bottom: 30rpx;
}
.empty-icon { font-size: 80rpx; opacity: 0.2; }
.empty-text { font-size: 26rpx; color: #94a3b8; font-weight: 600; }

/* FAB */
.fab-container {
  position: fixed; bottom: 60rpx; left: 40rpx; right: 40rpx; z-index: 100;
}
.fab-btn {
  height: 100rpx; background: linear-gradient(135deg, #1e293b, #334155);
  border-radius: 50rpx; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 28rpx; font-weight: 800; gap: 16rpx;
  box-shadow: 0 20rpx 40rpx rgba(15, 23, 42, 0.2);
  position: relative; overflow: hidden;
}
.fab-btn .plus { font-size: 40rpx; margin-top: -4rpx; }

.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,0.1) 50%, transparent 65%);
  animation: shimmer 4s infinite ease-in-out;
}
@keyframes shimmer {
  0% { transform: translateX(-150%) skewX(-20deg); }
  100% { transform: translateX(150%) skewX(-20deg); }
}

.list-bottom-spacer { height: 200rpx; }
</style>
