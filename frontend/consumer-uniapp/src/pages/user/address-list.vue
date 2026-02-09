<template>
  <view class="container">
    <!-- Address List -->
    <scroll-view class="address-list" scroll-y>
      <view v-if="addressList.length > 0" class="list-content">
        <view 
          v-for="address in addressList" 
          :key="address.id" 
          class="address-card"
          :class="{ default: address.is_default === 'Y' }"
        >
          <view class="address-main" @click="selectAddress(address)">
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
            <view class="action-btn" @click.stop="editAddress(address)">
              <uni-icons type="compose" size="18" color="#64748b"></uni-icons>
            </view>
            <view class="action-btn" @click.stop="deleteAddress(address)">
              <uni-icons type="trash" size="18" color="#f43f5e"></uni-icons>
            </view>
          </view>
        </view>
      </view>

      <!-- Empty State -->
      <view v-else class="empty-state">
        <text class="empty-icon">📍</text>
        <text class="empty-text">暂无收货地址</text>
        <text class="empty-sub">添加地址，享受便捷的冷链配送服务</text>
      </view>
    </scroll-view>

    <!-- Add Button -->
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
import { onShow } from '@dcloudio/uni-app';
import { getAddressList, deleteAddress as deleteAddressApi, type Address } from '@/api/address';

const addressList = ref<Address[]>([]);
const loading = ref(false);

onMounted(() => {
  loadAddresses();
});

onShow(() => {
  loadAddresses();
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
  // 如果是选择模式，返回地址
  const pages = getCurrentPages();
  const prevPage = pages[pages.length - 2];
  if (prevPage && (prevPage as any).$vm && (prevPage as any).$vm.selectedAddress !== undefined) {
    (prevPage as any).$vm.selectedAddress = address;
    uni.navigateBack();
  }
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
      background: #fff;
      border-radius: 24rpx;
      padding: 30rpx;
      margin-bottom: 20rpx;
      display: flex;
      align-items: flex-start;
      box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.03);
      border: 2rpx solid transparent;

      &.default {
        border-color: #6366f1;
      }

      .address-main {
        flex: 1;

        .user-info {
          display: flex;
          align-items: center;
          margin-bottom: 12rpx;

          .name {
            font-size: 30rpx;
            font-weight: 700;
            color: #1e293b;
            margin-right: 20rpx;
          }

          .phone {
            font-size: 26rpx;
            color: #64748b;
          }

          .default-tag {
            margin-left: 16rpx;
            padding: 4rpx 12rpx;
            background: rgba(99, 102, 241, 0.1);
            color: #6366f1;
            font-size: 20rpx;
            border-radius: 8rpx;
          }

          .address-tag {
            margin-left: 16rpx;
            padding: 4rpx 12rpx;
            background: #f1f5f9;
            color: #64748b;
            font-size: 20rpx;
            border-radius: 8rpx;
          }
        }

        .address-detail {
          font-size: 26rpx;
          color: #475569;
          line-height: 1.6;
        }
      }

      .address-actions {
        display: flex;
        gap: 20rpx;
        margin-left: 20rpx;

        .action-btn {
          width: 56rpx;
          height: 56rpx;
          border-radius: 28rpx;
          background: #f8fafc;
          display: flex;
          align-items: center;
          justify-content: center;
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
