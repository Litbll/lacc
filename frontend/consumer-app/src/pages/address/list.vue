<template>
  <view class="address-page page-container">
    <view v-for="addr in addresses" :key="addr.id" class="card address-card" @tap="selectAddress(addr)">
      <view class="flex-between">
        <view class="flex items-center">
          <text class="text-bold">{{ addr.name }}</text>
          <text class="tag" style="margin-left:12rpx;background:#E6F7FF;color:#1890FF;" v-if="addr.is_default === 'Y' || addr.is_default === '1'">默认</text>
          <text class="tag" style="margin-left:8rpx;background:#F6FFED;color:#52C41A;" v-if="addr.tag">{{ addr.tag }}</text>
        </view>
        <text class="text-sm text-secondary">{{ addr.phone }}</text>
      </view>
      <text class="text-sm text-secondary mt-sm" style="display:block;">{{ addr.city }} {{ addr.district }} {{ addr.detail }}</text>
      <view class="address-actions">
        <text class="action-link" @tap.stop="editAddress(addr.id)">✏️ 编辑</text>
        <text class="action-link" @tap.stop="setDefault(addr.id)" v-if="addr.is_default !== 'Y' && addr.is_default !== '1'">⭐ 设为默认</text>
        <text class="action-link text-danger" @tap.stop="deleteAddress(addr.id)">🗑️ 删除</text>
      </view>
    </view>

    <view class="empty-state" v-if="!addresses.length">
      <text style="font-size:64rpx;">📍</text>
      <text class="empty-text">暂无收货地址</text>
    </view>

    <view class="add-bar">
      <button class="btn btn-primary btn-block" @tap="addAddress">+ 新增收货地址</button>
    </view>
    <view style="height:140rpx;"></view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const addresses = ref<any[]>([])
const selectMode = ref(false)

onLoad((query: any) => { if (query?.select === '1') selectMode.value = true })
onShow(loadAddresses)

async function loadAddresses() {
  const res: any = await request({ url: '/addresses' })
  addresses.value = res?.data || []
}

function selectAddress(addr: any) {
  if (selectMode.value) {
    uni.setStorageSync('selected_address', JSON.stringify(addr))
    uni.navigateBack()
  }
}

function addAddress() { uni.navigateTo({ url: '/pages/address/edit' }) }
function editAddress(id: number) { uni.navigateTo({ url: `/pages/address/edit?id=${id}` }) }

async function setDefault(id: number) {
  await request({ url: `/addresses/${id}/set-default`, method: 'POST' })
  uni.showToast({ title: '已设为默认', icon: 'success' })
  loadAddresses()
}

async function deleteAddress(id: number) {
  uni.showModal({
    title: '提示', content: '确定删除该地址？',
    success: async (r) => {
      if (r.confirm) {
        await request({ url: `/addresses/${id}`, method: 'DELETE' })
        uni.showToast({ title: '已删除', icon: 'success' })
        loadAddresses()
      }
    },
  })
}
</script>

<style scoped>
.address-card { position: relative; }
.address-actions { display: flex; gap: 24rpx; margin-top: 16rpx; }
.action-link { font-size: 24rpx; color: var(--color-primary); }
.add-bar {
  position: fixed; bottom: 0; left: 0; right: 0;
  padding: 16rpx 32rpx;
  padding-bottom: calc(16rpx + var(--safe-bottom));
  background: var(--color-card);
  box-shadow: 0 -2rpx 12rpx rgba(0,0,0,0.06);
}
</style>
