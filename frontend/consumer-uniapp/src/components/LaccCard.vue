<template>
  <view 
    class="lacc-card" 
    :class="[
      glass ? 'glass' : '',
      hover ? 'hover-effect' : '',
      padding ? 'has-padding' : ''
    ]"
    :style="customStyle"
    @click="$emit('click')"
  >
    <slot></slot>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps({
  glass: { type: Boolean, default: false },
  hover: { type: Boolean, default: false },
  padding: { type: [Boolean, String], default: true },
  margin: { type: String, default: '20rpx' },
  borderRadius: { type: String, default: '24rpx' }
});

defineEmits(['click']);

const customStyle = computed(() => ({
  margin: props.margin,
  borderRadius: props.borderRadius
}));
</script>

<style lang="scss" scoped>
.lacc-card {
  background: #ffffff;
  border: 1px solid rgba(2, 6, 23, 0.05);
  box-shadow: 0 4rpx 12rpx rgba(2, 6, 23, 0.03);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  position: relative;

  &.glass {
    background: rgba(255, 255, 255, 0.85);
    backdrop-filter: blur(12px) saturate(180%);
    border: 1px solid rgba(255, 255, 255, 0.4);
  }

  &.hover-effect:active {
    transform: scale(0.98);
    background: rgba(248, 250, 252, 0.9);
  }

  &.has-padding {
    padding: 30rpx;
  }
}
</style>
