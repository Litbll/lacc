<template>
  <view class="edit-page">
    <view class="nav-space" :style="{ height: statusBarHeight + 'px' }"></view>
    <view class="content-wrap">
      <view class="page-header">
        <text class="page-title">{{ isEdit ? '编辑收货地址' : '新增收货地址' }}</text>
        <text class="page-subtitle">让配送更精准，让新鲜更及时</text>
      </view>
      <view class="glass-card form-container">
        <view class="form-item" :class="{ focus: focusField === 'name' }">
          <text class="label">收货人</text>
          <input 
            v-model="form.name" 
            placeholder="姓名" 
            placeholder-class="p-class"
            class="input-box" 
            @focus="focusField = 'name'" 
            @blur="focusField = ''" 
          />
        </view>
        <view class="form-item" :class="{ focus: focusField === 'phone' }">
          <text class="label">手机号</text>
          <input 
            v-model="form.phone" 
            type="number" 
            maxlength="11" 
            placeholder="11位手机号" 
            placeholder-class="p-class"
            class="input-box" 
            @focus="focusField = 'phone'" 
            @blur="focusField = ''" 
          />
        </view>
        <picker mode="region" @change="onRegionChange" :value="[form.province, form.city, form.district]">
          <view class="form-item" :class="{ focus: focusField === 'region' }">
            <text class="label">所在地区</text>
            <view class="region-val" :class="{ empty: !form.city }">
              {{ form.city ? `${form.province} ${form.city} ${form.district}` : '点击选择省/市/区' }}
            </view>
            <text class="arrow">›</text>
          </view>
        </picker>
        <view class="form-item detail-item" :class="{ focus: focusField === 'detail' }">
          <text class="label">详细地址</text>
          <view class="input-wrap">
            <textarea 
              v-model="form.detail" 
              placeholder="楼栋/门牌号等 (输入关键词可获取建议)" 
              placeholder-class="p-class"
              class="input-box area" 
              auto-height
              @input="onDetailInput"
              @focus="focusField = 'detail'" 
              @blur="onDetailBlur" 
            />
            <scroll-view 
              v-if="suggestions.length > 0" 
              scroll-y 
              class="poi-suggestions"
            >
              <view 
                v-for="(s, idx) in suggestions" 
                :key="idx" 
                class="poi-item" 
                @tap="selectPOI(s)"
              >
                <text class="poi-name">{{ s.name }}</text>
                <text class="poi-addr">{{ s.district }}{{ s.address }}</text>
              </view>
            </scroll-view>
          </view>
        </view>
        <view class="coords-info" v-if="form.lat && form.lng">
          <text class="coords-text">坐标: {{ form.lng.toFixed(6) }}, {{ form.lat.toFixed(6) }}</text>
        </view>
        <view class="form-item tag-item">
          <text class="label">快捷标签</text>
          <view class="tag-group">
            <view 
              v-for="t in tagOptions" 
              :key="t.label" 
              class="tag-pill" 
              :class="{ active: form.tag === t.label }"
              @tap="form.tag = form.tag === t.label ? '' : t.label"
            >
              <text class="tag-icon">{{ t.icon }}</text>
              <text>{{ t.label }}</text>
            </view>
          </view>
        </view>
        <view class="form-item no-border">
          <text class="label flex-1">设为默认地址</text>
          <switch 
            :checked="form.is_default === 'Y'" 
            @change="onDefaultChange" 
            color="#3b82f6" 
            style="transform: scale(0.8);"
          />
        </view>
      </view>
      <view class="action-section">
        <view class="save-btn" :class="{ loading: saving }" @tap="saveAddress">
          <text v-if="!saving">确认保存</text>
          <text v-else>正在同步...</text>
          <view class="btn-shimmer" v-if="!saving"></view>
        </view>
        <view class="del-btn" v-if="isEdit" @tap="handleDelete">
          <text>删除该地址</text>
        </view>
      </view>
    </view>
  </view>
</template>
<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { request } from '../../utils/request'
const isEdit = ref(false)
const addressId = ref(0)
const saving = ref(false)
const statusBarHeight = ref(44)
const focusField = ref('')
const suggestions = ref<any[]>([])
const tagOptions = [
  { label: '家', icon: '🏠' },
  { label: '公司', icon: '🏢' },
  { label: '学校', icon: '🎓' }
]
const form = reactive({
  name: '', 
  phone: '', 
  province: '',
  city: '', 
  district: '', 
  detail: '',
  tag: '', 
  is_default: 'N', 
  lat: 22.5431, 
  lng: 114.0579,
})
onLoad(async (query: any) => {
  uni.getSystemInfo({ success: (i: any) => { statusBarHeight.value = i.statusBarHeight || 44 } })
    if (query?.id) {
    isEdit.value = true
    addressId.value = Number(query.id)
    loadDetails()
    locateUser()
  }
})
function locateUser() {
  uni.getLocation({
    type: 'gcj02',
    success: (res) => {
      form.lat = res.latitude
      form.lng = res.longitude
    },
    fail: () => {
      console.log('Location failed')
    }
  })
}
async function loadDetails() {
  try {
    const res: any = await request({ url: '/addresses' })
    const addr = (res || []).find((a: any) => a.id == addressId.value)
    if (addr) {
      Object.assign(form, {
        name: addr.name, phone: addr.phone,
        province: addr.province || '', 
        city: addr.city, district: addr.district,
        detail: addr.detail, tag: addr.tag || '',
        is_default: addr.is_default, lat: addr.lat, lng: addr.lng,
      })
    }
  } catch {}
}
function onRegionChange(e: any) {
  const vals = e.detail.value
  form.province = vals[0]
  form.city = vals[1]
  form.district = vals[2]
}
function onDefaultChange(e: any) {
  form.is_default = e.detail.value ? 'Y' : 'N'
}
let inputTimer: any = null
function onDetailInput(e: any) {
  const code = e.detail.value
  if (!code || code.length < 2) {
    suggestions.value = []
    return
  }
  clearTimeout(inputTimer)
  inputTimer = setTimeout(() => {
    fetchSuggestions(code)
  }, 400)
}
async function fetchSuggestions(keyword: string) {
  const city = form.city || ''
  try {
    const res: any = await request({
      url: '/amap/inputtips',
      method: 'GET',
      data: {
        keywords: keyword,
        city: city
      },
      showError: false
    })
    if (res?.tips) {
      suggestions.value = res.tips.filter((t: any) => typeof t.location === 'string' && t.location.length > 0)
    } else {
      suggestions.value = []
    }
  } catch (e) {
    suggestions.value = []
  }
}
function selectPOI(poi: any) {
  form.detail = poi.name
  if (poi.location) {
    if (typeof poi.location === 'string') {
      const [lng, lat] = poi.location.split(',')
      form.lng = parseFloat(lng)
      form.lat = parseFloat(lat)
    } else if (typeof poi.location === 'object') {
      form.lng = poi.location.lng || poi.location.longitude
      form.lat = poi.location.lat || poi.location.latitude
    }
  }
  // 自动填充省市区 (v3 inputtips 的 district 通常包含省市区信息)
  if (poi.district && typeof poi.district === 'string') {
    const d = poi.district
    // 简单解析，实际中可能需要更复杂的逻辑或调用逆地理编码
    if (d.includes('省')) form.province = d.split('省')[0] + '省'
    if (d.includes('市')) form.city = d.split('市')[0].split('省').pop() + '市'
    if (d.includes('区')) form.district = d.split('区')[0].split('市').pop() + '区'
    else if (d.includes('县')) form.district = d.split('县')[0].split('市').pop() + '县'
  }
  suggestions.value = []
}
function onDetailBlur() {
  setTimeout(() => {
    suggestions.value = []
    focusField.value = ''
  }, 200)
}
async function saveAddress() {
  if (!form.name || !form.phone || !form.city || !form.detail) {
    uni.showToast({ title: '请完善收货信息', icon: 'none' })
    return
  }
  if (!/^1[3-9]\d{9}$/.test(form.phone)) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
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
  } catch (err) {
    uni.showToast({ title: '保存失败', icon: 'none' })
  } finally {
    saving.value = false
  }
}
function handleDelete() {
  uni.showModal({
    title: '确认删除',
    content: '删除后无法恢复，确定继续吗？',
    confirmColor: '#f43f5e',
    success: async (res) => {
      if (res.confirm) {
        try {
          await request({ url: `/addresses/${addressId.value}`, method: 'DELETE' })
          uni.showToast({ title: '已删除', icon: 'success' })
          setTimeout(() => uni.navigateBack(), 800)
        } catch {
          uni.showToast({ title: '删除失败', icon: 'none' })
        }
      }
    }
  })
}
function goBack() { uni.navigateBack() }
</script>
<style scoped>
.edit-page {
  min-height: 100vh;
  background: linear-gradient(145deg, #e8edf5 0%, #dce3ed 35%, #e4ecf4 65%, #f0f4f8 100%);
  padding: 0 32rpx 100rpx;
}
.content-wrap { position: relative; z-index: 10; }
.page-header { padding: 40rpx 0 60rpx; }
.page-title { font-size: 48rpx; font-weight: 800; color: #1e293b; display: block; }
.page-subtitle { font-size: 24rpx; color: #94a3b8; margin-top: 12rpx; display: block; }
.glass-card {
  background: rgba(255,255,255,0.55);
  backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
  border-radius: 36rpx;
  border: 1px solid rgba(255,255,255,0.6);
  box-shadow: 0 20rpx 40rpx rgba(100,120,160,0.06),
              inset 0 1rpx 0 rgba(255,255,255,0.7);
  padding: 10rpx 40rpx;
  position: relative; overflow: hidden;
}
.glass-card::before {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2rpx;
  background: linear-gradient(90deg, transparent 5%, rgba(255,255,255,0.9) 50%, transparent 95%);
}
.form-item {
  display: flex; align-items: center;
  padding: 40rpx 0;
  border-bottom: 1px solid rgba(200,210,230,0.3);
  transition: all 0.3s;
}
.form-item.no-border { border-bottom: none; }
.form-item.focus { border-bottom-color: rgba(59, 130, 246, 0.35); }
.label { width: 150rpx; font-size: 28rpx; font-weight: 700; color: #64748b; flex-shrink: 0; }
.input-box { flex: 1; font-size: 30rpx; color: #1e293b; font-weight: 600; }
.p-class { color: #cbd5e1; font-weight: 400; font-size: 28rpx; }
.region-val { flex: 1; font-size: 30rpx; font-weight: 600; color: #1e293b; }
.region-val.empty { color: #cbd5e1; font-weight: 400; font-size: 28rpx; }
.arrow { color: #cbd5e1; font-size: 32rpx; margin-left: 10rpx; }
.detail-item { align-items: flex-start; }
.input-wrap { flex: 1; position: relative; }
.input-box.area { width: 100%; min-height: 120rpx; padding-top: 4rpx; line-height: 1.5; }
.poi-suggestions {
  position: absolute; top: 100%; left: 0; right: 0;
  background: rgba(255,255,255,0.75);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border-radius: 20rpx;
  max-height: 400rpx; z-index: 100;
  box-shadow: 0 10rpx 30rpx rgba(100,120,160,0.12);
  margin-top: 10rpx;
  border: 1px solid rgba(255,255,255,0.5);
}
.poi-item { padding: 24rpx; border-bottom: 1px solid rgba(200,210,230,0.2); }
.poi-item:active { background: rgba(59, 130, 246, 0.05); }
.poi-name { font-size: 28rpx; font-weight: 700; color: #1e293b; display: block; }
.poi-addr { font-size: 22rpx; color: #94a3b8; display: block; margin-top: 4rpx; }
.tag-item { border-bottom: none; padding-top: 50rpx; flex-direction: column; align-items: flex-start; gap: 24rpx; }
.tag-group { display: flex; gap: 20rpx; }
.tag-pill {
  padding: 12rpx 32rpx; border-radius: 30rpx;
  background: rgba(241,245,249,0.5);
  backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
  border: 1px solid rgba(255,255,255,0.4);
  display: flex; align-items: center; gap: 10rpx;
  transition: all 0.2s;
}
.tag-pill text { font-size: 24rpx; font-weight: 700; color: #64748b; }
.tag-pill.active {
  background: rgba(239,246,255,0.6); border-color: rgba(59,130,246,0.35); 
  box-shadow: 0 4rpx 15rpx rgba(59, 130, 246, 0.12), 0 0 0 2rpx rgba(59,130,246,0.08);
}
.tag-pill.active text { color: #3b82f6; }
.tag-icon { font-size: 28rpx; }
.action-section { padding: 80rpx 20rpx 0; }
.save-btn {
  height: 100rpx;
  background: rgba(59, 130, 246, 0.85);
  border-radius: 100rpx !important; display: flex; align-items: center; justify-content: center;
  color: #fff; font-size: 30rpx; font-weight: 800;
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255,255,255,0.3);
  box-shadow: 0 12rpx 32rpx rgba(59, 130, 246, 0.25);
  position: relative; overflow: hidden;
  transition: all 0.2s;
}
.save-btn:active {
  transform: scale(0.97);
}
.save-btn.loading { opacity: 0.8; }
.btn-shimmer {
  position: absolute; inset: 0;
  background: linear-gradient(110deg, transparent 35%, rgba(255,255,255,0.15) 50%, transparent 65%);
  animation: shimmer 4s infinite ease-in-out;
}
@keyframes shimmer {
  0% { transform: translateX(-150%) skewX(-20deg); }
  100% { transform: translateX(150%) skewX(-20deg); }
}
.coords-info {
  padding: 10rpx 40rpx;
  margin-top: -20rpx;
}
.coords-text {
  font-size: 20rpx;
  color: #94a3b8;
  font-family: monospace;
}
.del-btn {
  margin-top: 40rpx; text-align: center; padding: 20rpx;
}
.del-btn text { font-size: 26rpx; color: #f43f5e; font-weight: 700; opacity: 0.7; }
.flex-1 { flex: 1; }
</style>
