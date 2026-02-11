<template>
  <view class="container">
    <scroll-view class="form-content" scroll-y>
      <view class="form-section">
        <view class="form-item">
          <text class="label">收货人</text>
          <input v-model="form.name" placeholder="请输入收货人姓名" maxlength="20" />
        </view>
        
        <view class="form-item">
          <text class="label">手机号</text>
          <input v-model="form.phone" type="number" placeholder="请输入手机号" maxlength="11" />
        </view>
        
        <view class="form-item" @click="showRegionPicker">
          <text class="label">所在地区</text>
          <view class="region-display">
            <text :class="{ placeholder: !form.city }">
              {{ form.city ? `${form.province} ${form.city} ${form.district}` : '请选择省市区' }}
            </text>
            <uni-icons type="right" size="16" color="#94a3b8"></uni-icons>
          </view>
        </view>
        
        <view class="form-item">
          <text class="label">详细地址</text>
          <textarea v-model="form.detail" placeholder="请输入街道、楼栋号等详细地址" maxlength="100" />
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
          <switch :checked="form.is_default" @change="form.is_default = ($event as any).detail.value" color="#6366f1" />
        </view>
      </view>
    </scroll-view>

    <!-- Save Button -->
    <view class="footer">
      <button class="btn-save" @click="submitForm">保存</button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { onLoad } from '@dcloudio/uni-app';
import { createAddress, updateAddress, getAddressList, type Address, type AddressCreate } from '@/api/address';

const isEdit = ref(false);
const addressId = ref<number | null>(null);

const tagOptions = ['家', '公司', '学校', '其他'];

const form = ref({
  name: '',
  phone: '',
  province: '山东省',
  city: '',
  district: '',
  detail: '',
  is_default: false,
  tag: ''
});

onLoad((options: any) => {
  if (options.id) {
    isEdit.value = true;
    addressId.value = parseInt(options.id);
    loadAddressData(addressId.value);
  }
});

async function loadAddressData(id: number) {
  try {
    const res = await getAddressList();
    const address = res.find((a: Address) => a.id === id);
    if (address) {
      form.value = {
        name: address.name,
        phone: address.phone,
        province: address.province || '山东省',
        city: address.city,
        district: address.district,
        detail: address.detail,
        is_default: address.is_default === 'Y',
        tag: address.tag || ''
      };
    }
  } catch (e) {
    console.error('加载地址数据失败:', e);
  }
}

function showRegionPicker() {
  uni.showActionSheet({
    itemList: ['济南市 历下区', '济南市 市中区', '济南市 槐荫区', '济南市 天桥区', '济南市 历城区'],
    success: (res) => {
      const regions = [
        { city: '济南市', district: '历下区' },
        { city: '济南市', district: '市中区' },
        { city: '济南市', district: '槐荫区' },
        { city: '济南市', district: '天桥区' },
        { city: '济南市', district: '历城区' },
      ];
      const selected = regions[res.tapIndex];
      form.value.province = '山东省';
      form.value.city = selected.city;
      form.value.district = selected.district;
    }
  });
}

async function submitForm() {
  if (!form.value.name.trim()) {
    uni.showToast({ title: '请输入收货人姓名', icon: 'none' });
    return;
  }
  if (!form.value.phone || form.value.phone.length !== 11) {
    uni.showToast({ title: '请输入正确的手机号', icon: 'none' });
    return;
  }
  if (!form.value.city) {
    uni.showToast({ title: '请选择所在地区', icon: 'none' });
    return;
  }
  if (!form.value.detail.trim()) {
    uni.showToast({ title: '请输入详细地址', icon: 'none' });
    return;
  }

  const data: AddressCreate = {
    name: form.value.name,
    phone: form.value.phone,
    province: form.value.province,
    city: form.value.city,
    district: form.value.district,
    detail: form.value.detail,
    tag: form.value.tag,
    is_default: form.value.is_default
  };

  try {
    if (isEdit.value && addressId.value) {
      await updateAddress(addressId.value, data);
      uni.showToast({ title: '修改成功', icon: 'success' });
    } else {
      await createAddress(data);
      uni.showToast({ title: '添加成功', icon: 'success' });
    }
    setTimeout(() => {
      uni.navigateBack();
    }, 1500);
  } catch (e) {
    console.error('保存地址失败:', e);
    uni.showToast({ title: '保存失败', icon: 'none' });
  }
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.form-content {
  height: calc(100vh - 140rpx);
  padding: 20rpx;

  .form-section {
    background: #fff;
    border-radius: 24rpx;
    overflow: hidden;

    .form-item {
      padding: 24rpx 30rpx;
      border-bottom: 1rpx solid #f8fafc;

      &:last-child {
        border-bottom: none;
      }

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
}

.footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 20rpx 40rpx calc(20rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 1rpx solid #f1f5f9;

  .btn-save {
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
</style>
