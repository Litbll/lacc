<template>
  <view class="edit-page page-container">
    <view class="card">
      <view class="form-item">
        <text class="form-label">收货人</text>
        <input v-model="form.name" placeholder="请输入姓名" class="form-input" />
      </view>
      <view class="form-item">
        <text class="form-label">手机号</text>
        <input v-model="form.phone" type="number" maxlength="11" placeholder="请输入手机号" class="form-input" />
      </view>
      <view class="form-item">
        <text class="form-label">城市</text>
        <input v-model="form.city" placeholder="如：深圳市" class="form-input" />
      </view>
      <view class="form-item">
        <text class="form-label">区县</text>
        <input v-model="form.district" placeholder="如：南山区" class="form-input" />
      </view>
      <view class="form-item">
        <text class="form-label">详细地址</text>
        <input v-model="form.detail" placeholder="楼栋/门牌号等" class="form-input" />
      </view>
      <view class="form-item">
        <text class="form-label">标签</text>
        <view class="tag-group">
          <text
            v-for="t in tagOptions"
            :key="t"
            class="tag-option"
            :class="{ active: form.tag === t }"
            @tap="form.tag = form.tag === t ? '' : t"
          >{{ t }}</text>
        </view>
      </view>
      <view class="form-item flex items-center">
        <text class="form-label">设为默认</text>
        <switch :checked="form.is_default === 'Y'" @change="(e: any) => form.is_default = e.detail.value ? 'Y' : 'N'" color="#2C3E50" />
      </view>
    </view>

    <button class="btn btn-primary btn-block mt-lg" :loading="saving" @tap="saveAddress">保 存</button>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'

const isEdit = ref(false)
const addressId = ref(0)
const saving = ref(false)
const tagOptions = ['🏠 家', '🏢 公司', '🎓 学校']

const form = reactive({
  name: '', phone: '', city: '', district: '', detail: '',
  tag: '', is_default: 'N', lat: 22.5431, lng: 114.0579,
})

onLoad(async (query: any) => {
  if (query?.id) {
    isEdit.value = true
    addressId.value = Number(query.id)
    uni.setNavigationBarTitle({ title: '编辑地址' })
    try {
      const res: any = await request({ url: '/addresses' })
      const addr = (res?.data || []).find((a: any) => a.id == addressId.value)
      if (addr) {
        Object.assign(form, {
          name: addr.name, phone: addr.phone,
          city: addr.city, district: addr.district,
          detail: addr.detail, tag: addr.tag || '',
          is_default: addr.is_default, lat: addr.lat, lng: addr.lng,
        })
      }
    } catch {}
  } else {
    uni.setNavigationBarTitle({ title: '新增地址' })
  }
})

async function saveAddress() {
  if (!form.name || !form.phone || !form.city || !form.district || !form.detail) {
    uni.showToast({ title: '请填写完整信息', icon: 'none' })
    return
  }
  saving.value = true
  try {
    const data = { ...form }
    if (isEdit.value) {
      await request({ url: `/addresses/${addressId.value}`, method: 'PUT', data })
    } else {
      await request({ url: '/addresses', method: 'POST', data })
    }
    uni.showToast({ title: '保存成功', icon: 'success' })
    setTimeout(() => uni.navigateBack(), 800)
  } catch {} finally {
    saving.value = false
  }
}
</script>

<style scoped>
.form-item {
  display: flex; align-items: center;
  padding: 24rpx 0;
  border-bottom: 1rpx solid var(--color-divider);
}
.form-item:last-child { border-bottom: none; }
.form-label { width: 160rpx; font-size: 28rpx; color: var(--color-text); flex-shrink: 0; }
.form-input { flex: 1; font-size: 28rpx; height: 56rpx; }
.tag-group { display: flex; gap: 12rpx; flex: 1; }
.tag-option {
  padding: 8rpx 20rpx; border-radius: 8rpx;
  font-size: 24rpx; background: var(--color-bg);
  color: var(--color-text-secondary);
}
.tag-option.active { background: #E8F0F8; color: var(--color-primary); font-weight: 600; }
</style>
