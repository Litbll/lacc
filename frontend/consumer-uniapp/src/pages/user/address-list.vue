<template>
  <view class="container">
    
    <scroll-view class="address-list" scroll-y>
      <view v-if="addressList.length > 0" class="list-content">
        <view 
          v-for="address in addressList" 
          :key="address.id" 
          class="address-card glass shadow-sm pressable"
          :class="{ default: address.is_default === 'Y' }"
          @click="selectAddress(address)"
        >
          <view class="address-main">
            <view class="user-info">
              <text class="name">{{ address.name }}</text>
              <text class="phone">{{ maskPhone(address.phone) }}</text>
              <view v-if="address.is_default === 'Y'" class="default-tag">默认</view>
              <view v-if="address.tag" class="address-tag">{{ address.tag }}</view>
            </view>
            <view class="address-detail">
              <text>{{ address.province }}{{ address.city }}{{ address.district }}{{ address.detail }}</text>
            </view>
          </view>
          <view class="address-actions">
            <view class="action-btn edit glass-btn" @click.stop="editAddress(address)">
              <uni-icons type="compose" size="16" color="#64748b"></uni-icons>
            </view>
            <view class="action-btn delete glass-btn" @click.stop="deleteAddress(address)">
              <uni-icons type="trash" size="16" color="#f43f5e"></uni-icons>
            </view>
          </view>
        </view>
      </view>

      
      <view v-else class="empty-state">
        <text class="empty-icon">📭</text>
        <text class="empty-text">暂无收货地址</text>
        <text class="empty-sub">添加地址，享受便捷的冷链配送服务</text>
      </view>
    </scroll-view>

    
    <view class="footer">
      <button class="btn-add" @click="addAddress">
        <uni-icons type="plusempty" size="18" color="#fff"></uni-icons>
        <text>新建地址</text>
      </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { onShow, onLoad, onUnload, getOpenerEventChannel } from '@dcloudio/uni-app';
import { getAddressList, deleteAddress as deleteAddressApi, type Address } from '@/api/address';

const addressList = ref<Address[]>([]);
const loading = ref(false);
const selectMode = ref(false);
const eventChannel = ref<any>(null);

function parseSelectFlag(value: unknown): boolean {
  if (value === true || value === 1) return true;
  if (typeof value === 'string') {
    const v = value.trim().toLowerCase();
    return v === '1' || v === 'true' || v === 'yes';
  }
  return false;
}

onMounted(() => {
  loadAddresses();
});

onLoad((options: any) => {
  const stored = uni.getStorageSync('selectAddressMode');
  selectMode.value = parseSelectFlag(options?.select) || parseSelectFlag(stored);
  if (selectMode.value) eventChannel.value = getOpenerEventChannel();
});

onShow(() => {
  loadAddresses();
});

onUnload(() => {
  uni.removeStorageSync('selectAddressMode');
});

async function loadAddresses() {
  loading.value = true;
  try {
    const res = await getAddressList();
    addressList.value = res;
  } catch (e) {
    console.error('获取地址列表失败:', e);
    uni.showToast({ title: '获取地址失败', icon: 'none' });
  } finally {
    loading.value = false;
  }
}

function maskPhone(phone: string): string {
  if (!phone || phone.length !== 11) return phone;
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2');
}

function selectAddress(address: Address) {
  if (!selectMode.value) return;
  if (eventChannel.value) {
    eventChannel.value.emit('selectAddress', address);
  }
  uni.setStorageSync('checkoutAddress', address);
  uni.removeStorageSync('selectAddressMode');
  uni.navigateBack();
}

function addAddress() {
  uni.navigateTo({ url: '/pages/user/address-form' });
}

function editAddress(address: Address) {
  uni.navigateTo({ url: `/pages/user/address-form?id=${address.id}` });
}

function deleteAddress(address: Address) {
  uni.showModal({
    title: '确认删除',
    content: '确定要删除该地址吗？',
    confirmColor: '#f43f5e',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteAddressApi(address.id);
          uni.showToast({ title: '已删除', icon: 'success' });
          loadAddresses();
        } catch (e) {
          console.error('删除地址失败:', e);
          uni.showToast({ title: '删除失败', icon: 'none' });
        }
      }
    }
  });
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
  padding-bottom: 140rpx;
}

.address-list {
  height: 100vh;
  padding: 20rpx;

  .list-content {
    .address-card {
      border-radius: 44rpx;
      padding: 40rpx;
      margin-bottom: 24rpx;
      display: flex;
      align-items: center;
      transition: all 0.2s ease;
      border: 2rpx solid transparent;

      &.default {
        border-color: #6366f1;
        background: rgba(99, 102, 241, 0.02);
      }

      &:active {
        transform: scale(0.98);
        filter: brightness(0.95);
      }

      .address-main {
        flex: 1;

        .user-info {
          display: flex;
          align-items: center;
          margin-bottom: 12rpx;

          .name {
            font-size: 32rpx;
            font-weight: 800;
            color: #1e1b4b;
            margin-right: 20rpx;
          }

          .phone {
            font-size: 26rpx;
            color: #64748b;
            font-weight: 600;
          }

          .default-tag {
            margin-left: 16rpx;
            padding: 4rpx 12rpx;
            background: #6366f1;
            color: #fff;
            font-size: 18rpx;
            border-radius: 8rpx;
            font-weight: 700;
          }

          .address-tag {
            margin-left: 16rpx;
            padding: 4rpx 12rpx;
            background: #f1f5f9;
            color: #64748b;
            font-size: 18rpx;
            border-radius: 8rpx;
            font-weight: 700;
          }
        }

        .address-detail {
          font-size: 26rpx;
          color: #94a3b8;
          font-weight: 600;
          line-height: 1.5;
        }
      }

      .address-actions {
        display: flex;
        gap: 20rpx;
        margin-left: 20rpx;

        .glass-btn {
          width: 72rpx;
          height: 72rpx;
          border-radius: 24rpx;
          background: rgba(255, 255, 255, 0.6);
          backdrop-filter: blur(8px);
          display: flex;
          align-items: center;
          justify-content: center;
          border: 1px solid rgba(255, 255, 255, 0.6);
          box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.03);
          transition: all 0.3s cubic-bezier(0.18, 0.89, 0.32, 1.28);

          &:active {
            transform: scale(0.9);
          }

          &.edit:active {
            box-shadow: 0 0 20rpx rgba(99, 102, 241, 0.3);
            border-color: rgba(99, 102, 241, 0.4);
          }

          &.delete:active {
            box-shadow: 0 0 20rpx rgba(244, 63, 94, 0.3);
            border-color: rgba(244, 63, 94, 0.4);
          }
        }
      }
    }
  }

  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 200rpx 40rpx;

    .empty-icon {
      font-size: 120rpx;
      margin-bottom: 30rpx;
    }

    .empty-text {
      font-size: 32rpx;
      font-weight: 600;
      color: #1e293b;
      margin-bottom: 16rpx;
    }

    .empty-sub {
      font-size: 26rpx;
      color: #94a3b8;
    }
  }
}

.footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 40rpx calc(20rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 1rpx solid #f1f5f9;

  .btn-add {
    width: 100%;
    height: 88rpx;
    background: #6366f1;
    color: #fff;
    font-size: 30rpx;
    border-radius: 44rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12rpx;
    border: none;

    &::after {
      border: none;
    }
  }
}
</style>
