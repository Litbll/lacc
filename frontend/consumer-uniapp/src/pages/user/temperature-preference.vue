<template>
  <view class="container">
    <scroll-view class="content" scroll-y>
      <!-- Info Card -->
      <view class="info-card">
        <view class="info-icon">❄️</view>
        <view class="info-text">
          <text class="title">冷链配送温控设置</text>
          <text class="desc">根据您的偏好设置默认配送温度，确保商品新鲜送达</text>
        </view>
      </view>

      <!-- Temperature Presets -->
      <view class="section">
        <view class="section-title">常用温度方案</view>
        <view class="preset-grid">
          <view
            v-for="preset in presets"
            :key="preset.name"
            class="preset-card"
            :class="{ active: selectedPreset === preset.name }"
            @click="selectPreset(preset)"
          >
            <view class="preset-icon">{{ preset.icon }}</view>
            <text class="preset-name">{{ preset.name }}</text>
            <text class="preset-temp">{{ preset.min }}°C ~ {{ preset.max }}°C</text>
          </view>
        </view>
      </view>

      <!-- Custom Temperature -->
      <view class="section">
        <view class="section-title">
          自定义温度
          <text class="subtitle">拖动滑块调整配送温度范围</text>
        </view>

        <view class="temp-slider-card">
          <view class="temp-display">
            <view class="temp-item">
              <text class="label">最低温</text>
              <text class="value" :style="{ color: getTempColor(tempRange[0]) }">{{ tempRange[0] }}°C</text>
            </view>
            <view class="temp-divider">~</view>
            <view class="temp-item">
              <text class="label">最高温</text>
              <text class="value" :style="{ color: getTempColor(tempRange[1]) }">{{ tempRange[1] }}°C</text>
            </view>
          </view>

          <view class="slider-container">
            <view class="slider-track">
              <view class="slider-fill" :style="{ left: getSliderLeft() + '%', right: getSliderRight() + '%' }"></view>
            </view>
            <view class="slider-labels">
              <text v-for="label in sliderLabels" :key="label">{{ label }}°C</text>
            </view>
            <slider
              class="temp-slider"
              :value="tempRange[0]"
              :min="slider.min"
              :max="slider.max"
              :step="slider.step"
              block-size="28"
              activeColor="#6366f1"
              backgroundColor="#e2e8f0"
              @change="onMinTempChange"
            />
            <slider
              class="temp-slider"
              :value="tempRange[1]"
              :min="slider.min"
              :max="slider.max"
              :step="slider.step"
              block-size="28"
              activeColor="#6366f1"
              backgroundColor="transparent"
              @change="onMaxTempChange"
            />
          </view>

          <view class="temp-warning" v-if="tempRange[0] > tempRange[1]">
            <uni-icons type="info-filled" size="16" color="#f59e0b"></uni-icons>
            <text>最低温度不能高于最高温度</text>
          </view>
        </view>
      </view>

      <!-- Special Requirements -->
      <view class="section">
        <view class="section-title">特殊要求</view>
        <view class="options-list">
          <view class="option-item">
            <view class="option-info">
              <text class="option-name">恒温配送</text>
              <text class="option-desc">全程保持温度恒定，避免波动</text>
            </view>
            <switch :checked="preferences.constantTemp" @change="preferences.constantTemp = ($event as any).detail.value" color="#6366f1" />
          </view>
          <view class="option-item">
            <view class="option-info">
              <text class="option-name">优先冷链</text>
              <text class="option-desc">优先使用专业冷链配送服务</text>
            </view>
            <switch :checked="preferences.priorityCold" @change="preferences.priorityCold = ($event as any).detail.value" color="#6366f1" />
          </view>
          <view class="option-item">
            <view class="option-info">
              <text class="option-name">温度提醒</text>
              <text class="option-desc">配送过程中温度异常时推送提醒</text>
            </view>
            <switch :checked="preferences.tempAlert" @change="preferences.tempAlert = ($event as any).detail.value" color="#6366f1" />
          </view>
        </view>
      </view>

      <!-- Product Type Preferences -->
      <view class="section">
        <view class="section-title">商品类型偏好</view>
        <view class="product-tags">
          <view
            v-for="type in productTypes"
            :key="type.name"
            class="product-tag"
            :class="{ active: preferences.productTypes.includes(type.name) }"
            @click="toggleProductType(type.name)"
          >
            <text class="tag-icon">{{ type.icon }}</text>
            <text class="tag-name">{{ type.name }}</text>
          </view>
        </view>
      </view>

      <view class="safe-bottom"></view>
    </scroll-view>

    <!-- Save Button -->
    <view class="footer">
      <button class="btn-save" @click="savePreferences">
        <text>保存设置</text>
      </button>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue';
import { getAppConfig } from '@/api/app-config';

const statusBarHeight = ref(0);
const selectedPreset = ref('冷藏');
const tempRange = ref<number[]>([-2, 4]);
const presets = ref<Array<{ name: string; icon: string; min: number; max: number; desc: string }>>([]);
const productTypes = ref<Array<{ name: string; icon: string }>>([]);
const slider = reactive({ min: -18, max: 4, step: 1 });

const preferences = reactive({
  constantTemp: true,
  priorityCold: true,
  tempAlert: true,
  productTypes: [] as string[],
});

const sliderLabels = computed(() => {
  const min = slider.min;
  const max = slider.max;
  const mid1 = Math.round((min + 0) / 2);
  const mid2 = Math.round((max + 0) / 2);
  const labels = [min, mid1, 0, mid2, max];
  return Array.from(new Set(labels)).sort((a, b) => a - b);
});

async function loadConfig() {
  try {
    const config = await getAppConfig();
    presets.value = config.temperature?.presets || presets.value;
    productTypes.value = config.temperature?.product_types || productTypes.value;

    slider.min = config.temperature?.slider?.min ?? slider.min;
    slider.max = config.temperature?.slider?.max ?? slider.max;
    slider.step = config.temperature?.slider?.step ?? slider.step;

    const defaults = config.temperature?.defaults;
    if (defaults) {
      selectedPreset.value = defaults.selected_preset || selectedPreset.value;
      tempRange.value = Array.isArray(defaults.temp_range) ? defaults.temp_range : tempRange.value;
      Object.assign(preferences, defaults.preferences || {});
    }
  } catch (error) {
    console.error('Failed to load app config:', error);
  }
}

onMounted(async () => {
  const info = uni.getSystemInfoSync();
  statusBarHeight.value = info.statusBarHeight || 0;
  await loadConfig();

  const saved = uni.getStorageSync('tempPreferences');
  if (saved) {
    tempRange.value = saved.tempRange || tempRange.value;
    Object.assign(preferences, saved.preferences || {});
    selectedPreset.value = saved.selectedPreset || selectedPreset.value;
  }
});

function getTempColor(temp: number): string {
  if (temp <= -12) return '#3b82f6';
  if (temp <= -6) return '#06b6d4';
  if (temp <= 0) return '#10b981';
  return '#f59e0b';
}

function getSliderLeft(): number {
  return ((tempRange.value[0] - slider.min) / (slider.max - slider.min)) * 100;
}

function getSliderRight(): number {
  return ((slider.max - tempRange.value[1]) / (slider.max - slider.min)) * 100;
}

function selectPreset(preset: { name: string; min: number; max: number }) {
  selectedPreset.value = preset.name;
  tempRange.value = [preset.min, preset.max];
}

function onMinTempChange(e: any) {
  const value = e.detail.value;
  if (value > tempRange.value[1]) {
    tempRange.value[1] = value;
  }
  tempRange.value[0] = value;
  selectedPreset.value = '';
}

function onMaxTempChange(e: any) {
  const value = e.detail.value;
  if (value < tempRange.value[0]) {
    tempRange.value[0] = value;
  }
  tempRange.value[1] = value;
  selectedPreset.value = '';
}

function toggleProductType(name: string) {
  const index = preferences.productTypes.indexOf(name);
  if (index > -1) {
    preferences.productTypes.splice(index, 1);
  } else {
    preferences.productTypes.push(name);
  }
}

function savePreferences() {
  const data = {
    tempRange: tempRange.value,
    preferences: { ...preferences },
    selectedPreset: selectedPreset.value,
  };
  uni.setStorageSync('tempPreferences', data);
  uni.showToast({ title: '保存成功', icon: 'success' });
  setTimeout(() => {
    uni.navigateBack();
  }, 1200);
}
</script>

<style lang="scss" scoped>
.container {
  min-height: 100vh;
  background: #f8fafc;
}

.content {
  height: calc(100vh - 200rpx - v-bind(statusBarHeight));
  padding: 20rpx;

  .info-card {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    border-radius: 24rpx;
    padding: 30rpx;
    display: flex;
    align-items: center;
    gap: 24rpx;
    margin-bottom: 30rpx;

    .info-icon {
      width: 80rpx;
      height: 80rpx;
      background: rgba(255, 255, 255, 0.2);
      border-radius: 20rpx;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 40rpx;
    }

    .info-text {
      flex: 1;

      .title {
        display: block;
        font-size: 30rpx;
        font-weight: 700;
        color: #fff;
        margin-bottom: 8rpx;
      }

      .desc {
        display: block;
        font-size: 24rpx;
        color: rgba(255, 255, 255, 0.8);
      }
    }
  }

  .section {
    margin-bottom: 30rpx;

    .section-title {
      font-size: 30rpx;
      font-weight: 700;
      color: #1e293b;
      margin-bottom: 20rpx;
      display: flex;
      flex-direction: column;

      .subtitle {
        font-size: 24rpx;
        color: #94a3b8;
        font-weight: 400;
        margin-top: 8rpx;
      }
    }

    .preset-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 20rpx;

      .preset-card {
        background: #fff;
        border-radius: 20rpx;
        padding: 24rpx;
        text-align: center;
        border: 2rpx solid transparent;
        transition: all 0.3s;

        &.active {
          border-color: #6366f1;
          background: rgba(99, 102, 241, 0.05);
        }

        .preset-icon {
          font-size: 48rpx;
          margin-bottom: 12rpx;
        }

        .preset-name {
          display: block;
          font-size: 28rpx;
          font-weight: 600;
          color: #1e293b;
          margin-bottom: 8rpx;
        }

        .preset-temp {
          display: block;
          font-size: 24rpx;
          color: #6366f1;
        }
      }
    }

    .temp-slider-card {
      background: #fff;
      border-radius: 24rpx;
      padding: 30rpx;

      .temp-display {
        display: flex;
        align-items: center;
        justify-content: space-around;
        margin-bottom: 30rpx;

        .temp-item {
          text-align: center;

          .label {
            display: block;
            font-size: 24rpx;
            color: #94a3b8;
            margin-bottom: 12rpx;
          }

          .value {
            display: block;
            font-size: 48rpx;
            font-weight: 800;
          }
        }

        .temp-divider {
          font-size: 36rpx;
          color: #cbd5e1;
        }
      }

      .slider-container {
        position: relative;
        padding: 20rpx 0;

        .slider-track {
          position: absolute;
          top: 50%;
          left: 20rpx;
          right: 20rpx;
          height: 8rpx;
          background: #e2e8f0;
          border-radius: 4rpx;
          transform: translateY(-50%);

          .slider-fill {
            position: absolute;
            top: 0;
            bottom: 0;
            background: linear-gradient(90deg, #6366f1, #8b5cf6);
            border-radius: 4rpx;
          }
        }

        .slider-labels {
          display: flex;
          justify-content: space-between;
          padding: 0 10rpx;
          margin-top: 40rpx;

          text {
            font-size: 22rpx;
            color: #94a3b8;
          }
        }

        .temp-slider {
          position: absolute;
          top: 10rpx;
          left: 0;
          right: 0;
          opacity: 0.8;
        }
      }

      .temp-warning {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8rpx;
        margin-top: 20rpx;
        padding: 16rpx;
        background: rgba(245, 158, 11, 0.1);
        border-radius: 12rpx;

        text {
          font-size: 24rpx;
          color: #f59e0b;
        }
      }
    }

    .options-list {
      background: #fff;
      border-radius: 24rpx;
      overflow: hidden;

      .option-item {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 24rpx 30rpx;
        border-bottom: 1rpx solid #f8fafc;

        &:last-child {
          border-bottom: none;
        }

        .option-info {
          .option-name {
            display: block;
            font-size: 28rpx;
            color: #1e293b;
            margin-bottom: 8rpx;
          }

          .option-desc {
            display: block;
            font-size: 24rpx;
            color: #94a3b8;
          }
        }
      }
    }

    .product-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 16rpx;

      .product-tag {
        display: flex;
        align-items: center;
        gap: 8rpx;
        padding: 16rpx 24rpx;
        background: #fff;
        border-radius: 32rpx;
        border: 2rpx solid transparent;
        transition: all 0.3s;

        &.active {
          border-color: #6366f1;
          background: rgba(99, 102, 241, 0.05);
        }

        .tag-icon {
          font-size: 32rpx;
        }

        .tag-name {
          font-size: 26rpx;
          color: #475569;
        }
      }
    }
  }

  .safe-bottom {
    height: 40rpx;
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
