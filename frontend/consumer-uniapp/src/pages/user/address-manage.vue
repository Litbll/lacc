<template>
  <view class="container">
    <!-- Address List -->
    <scroll-view class="address-list" scroll-y>
      <view v-if="addressList.length > 0" class="list-content">
        <view 
          v-for="address in addressList" 
          :key="address.id" 
          class="address-card"
          :class="{ default: address.isDefault }"
          @click="selectAddress(address)"
        >
          <view class="address-main">
            <view class="user-info">
              <text class="name">{{ address.name }}</text>
              <text class="phone">{{ maskPhone(address.phone) }}</text>
              <view v-if="address.isDefault" class="default-tag">默认</view>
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

    <!-- Address Form Popup -->
    <uni-popup ref="formPopup" type="bottom" :safe-area="true">
      <view class="form-popup">
        <view class="form-header">
          <text class="form-title">{{ isEdit ? '编辑地址' : '新建地址' }}</text>
          <view class="close-btn" @click="closeForm">
            <uni-icons type="closeempty" size="20" color="#64748b"></uni-icons>
          </view>
        </view>
        
        <scroll-view class="form-body" scroll-y>
          <view class="form-item">
            <text class="label">收货人</text>
            <input v-model="form.name" placeholder="请输入收货人姓名" maxlength="20" />
          </view>
          
          <view class="form-item">
            <text class="label">手机号码</text>
            <input v-model="form.phone" type="number" placeholder="请输入手机号码" maxlength="11" />
          </view>
          
          <view class="form-item" @click="showRegionPicker">
            <text class="label">所在地区</text>
            <view class="region-display">
              <text :class="{ placeholder: !form.province }">
                {{ form.province ? `${form.province} ${form.city} ${form.district}` : '请选择省市区' }}
              </text>
              <uni-icons type="right" size="16" color="#94a3b8"></uni-icons>
            </view>
          </view>
          
          <view class="form-item">
            <text class="label">详细地址</text>
            <textarea v-model="form.detail" placeholder="请输入街道、楼牌号等详细地址" maxlength="100" />
          </view>
          
          <view class="form-item">
            <text class="label">地址标签</text>
            <view class="tag-list">
              <view 
                v-for="tag in tagOptions" 
                :key="tag"
                class="tag-item"
                :class="{ active: form.tag === tag }"
                @click="form.tag = tag"
              >
                {{ tag }}
              </view>
            </view>
          </view>
          
          <view class="form-item switch-item">
            <text class="label">设为默认地址</text>
            <switch :checked="form.isDefault" @change="form.isDefault = ($event as any).detail.value" color="#6366f1" />
          </view>
        </scroll-view>

        <view class="form-footer">
          <button class="btn-submit" @click="submitForm">保存</button>
        </view>
      </view>
    </uni-popup>

    <!-- Region Picker -->
    <picker mode="region" @change="onRegionChange" ref="regionPicker">
      <view></view>
    </picker>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { onLoad, onShow } from '@dcloudio/uni-app';

import {
  getAddressList,
  createAddress,
  updateAddress,
  deleteAddress as deleteAddressApi,
  type Address as ApiAddress,
} from '@/api/address';
import { isLoggedIn } from '@/api/auth';

interface Address {
  id: number;
  name: string;
  phone: string;
  province: string;
  city: string;
  district: string;
  detail: string;
  isDefault: boolean;
  tag?: string;
}

const statusBarHeight = ref(0);
const formPopup = ref<any>(null);
const isEdit = ref(false);
const currentEditId = ref<number | null>(null);
const selectMode = ref(false);

const tagOptions = ['Home', 'Company', 'School', 'Other'];

const form = ref({
  name: '',
  phone: '',
  province: '',
  city: '',
  district: '',
  detail: '',
  isDefault: false,
  tag: '',
});

const addressList = ref<Address[]>([]);

function mapAddress(item: ApiAddress): Address {
  return {
    id: item.id,
    name: item.name,
    phone: item.phone,
    province: item.province || '',
    city: item.city,
    district: item.district,
    detail: item.detail,
    isDefault: item.is_default === 'Y',
    tag: item.tag || '',
  };
}

async function loadAddresses() {
  if (!isLoggedIn()) {
    addressList.value = [];
    return;
  }
  try {
    const data = await getAddressList();
    addressList.value = data.map(mapAddress);
  } catch (e) {
    console.error('Failed to load addresses:', e);
  }
}

onLoad((options: any) => {
  if (options.select) {
    selectMode.value = true;
  }
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
  loadAddresses();
});

onShow(() => {
  loadAddresses();
});

function maskPhone(phone: string): string {
  if (!phone || phone.length !== 11) return phone;
  return phone.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2');
}

function goBack() {
  uni.navigateBack();
}

function selectAddress(address: Address) {
  if (selectMode.value) {
    const pages = getCurrentPages();
    const prevPage = pages[pages.length - 2];
    if (prevPage) {
      (prevPage as any).$vm.selectedAddress = address;
    }
    uni.navigateBack();
  }
}

function addAddress() {
  isEdit.value = false;
  currentEditId.value = null;
  resetForm();
  formPopup.value?.open();
}

function editAddress(address: Address) {
  isEdit.value = true;
  currentEditId.value = address.id;
  form.value = {
    name: address.name,
    phone: address.phone,
    province: address.province,
    city: address.city,
    district: address.district,
    detail: address.detail,
    isDefault: address.isDefault,
    tag: address.tag ?? '',
  };
  formPopup.value?.open();
}

function deleteAddress(address: Address) {
  uni.showModal({
    title: 'Delete address',
    content: 'Are you sure you want to delete this address?',
    confirmColor: '#f43f5e',
    success: async (res) => {
      if (res.confirm) {
        try {
          await deleteAddressApi(address.id);
          await loadAddresses();
          uni.showToast({ title: 'Deleted', icon: 'success' });
        } catch (e) {
          uni.showToast({ title: 'Delete failed', icon: 'none' });
        }
      }
    },
  });
}

function closeForm() {
  formPopup.value?.close();
}

function resetForm() {
  form.value = {
    name: '',
    phone: '',
    province: '',
    city: '',
    district: '',
    detail: '',
    isDefault: false,
    tag: '',
  };
}

function showRegionPicker() {
  uni.showActionSheet({
    itemList: ['Shandong Jinan Lixia', 'Shandong Jinan Shizhong', 'Shandong Jinan Huaiyin', 'Shandong Jinan Tianqiao'],
    success: (res) => {
      const regions = [
        ['Shandong', 'Jinan', 'Lixia'],
        ['Shandong', 'Jinan', 'Shizhong'],
        ['Shandong', 'Jinan', 'Huaiyin'],
        ['Shandong', 'Jinan', 'Tianqiao'],
      ];
      const [province, city, district] = regions[res.tapIndex];
      form.value.province = province;
      form.value.city = city;
      form.value.district = district;
    },
  });
}

function onRegionChange(e: any) {
  const [province, city, district] = e.detail.value;
  form.value.province = province;
  form.value.city = city;
  form.value.district = district;
}

async function submitForm() {
  if (!form.value.name.trim()) {
    uni.showToast({ title: 'Enter recipient name', icon: 'none' });
    return;
  }
  if (!form.value.phone || form.value.phone.length !== 11) {
    uni.showToast({ title: 'Enter a valid phone number', icon: 'none' });
    return;
  }
  if (!form.value.province) {
    uni.showToast({ title: 'Select a region', icon: 'none' });
    return;
  }
  if (!form.value.detail.trim()) {
    uni.showToast({ title: 'Enter address detail', icon: 'none' });
    return;
  }

  const payload = {
    name: form.value.name,
    phone: form.value.phone,
    province: form.value.province,
    city: form.value.city,
    district: form.value.district,
    detail: form.value.detail,
    tag: form.value.tag || undefined,
    is_default: form.value.isDefault,
  };

  try {
    if (isEdit.value && currentEditId.value) {
      await updateAddress(currentEditId.value, payload);
      uni.showToast({ title: 'Updated', icon: 'success' });
    } else {
      await createAddress(payload);
      uni.showToast({ title: 'Created', icon: 'success' });
    }
    await loadAddresses();
    closeForm();
  } catch (e) {
    uni.showToast({ title: 'Save failed', icon: 'none' });
  }
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
  padding-bottom: 140rpx;
}

.address-list {
  height: calc(100vh - 200rpx - v-bind(statusBarHeight));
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

.form-popup {
  background: #fff;
  border-radius: 40rpx 40rpx 0 0;
  max-height: 80vh;

  .form-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 30rpx;
    border-bottom: 1rpx solid #f1f5f9;

    .form-title {
      font-size: 32rpx;
      font-weight: 700;
      color: #1e293b;
    }

    .close-btn {
      width: 60rpx;
      height: 60rpx;
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .form-body {
    max-height: 60vh;
    padding: 20rpx 30rpx;

    .form-item {
      padding: 24rpx 0;
      border-bottom: 1rpx solid #f8fafc;

      .label {
        display: block;
        font-size: 26rpx;
        color: #64748b;
        margin-bottom: 16rpx;
      }

      input, textarea {
        width: 100%;
        font-size: 30rpx;
        color: #1e293b;
      }

      textarea {
        height: 120rpx;
      }

      .region-display {
        display: flex;
        align-items: center;
        justify-content: space-between;

        text {
          font-size: 30rpx;
          color: #1e293b;

          &.placeholder {
            color: #94a3b8;
          }
        }
      }

      .tag-list {
        display: flex;
        gap: 20rpx;

        .tag-item {
          padding: 12rpx 32rpx;
          background: #f8fafc;
          border-radius: 28rpx;
          font-size: 26rpx;
          color: #64748b;

          &.active {
            background: rgba(99, 102, 241, 0.1);
            color: #6366f1;
          }
        }
      }

      &.switch-item {
        display: flex;
        align-items: center;
        justify-content: space-between;

        .label {
          margin-bottom: 0;
        }
      }
    }
  }

  .form-footer {
    padding: 20rpx 30rpx calc(20rpx + env(safe-area-inset-bottom));
    border-top: 1rpx solid #f1f5f9;

    .btn-submit {
      width: 100%;
      height: 88rpx;
      background: #6366f1;
      color: #fff;
      font-size: 30rpx;
      border-radius: 44rpx;
      border: none;

      &::after {
        border: none;
      }
    }
  }
}
</style>
