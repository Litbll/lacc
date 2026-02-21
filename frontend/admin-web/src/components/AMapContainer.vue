<script setup lang="ts">
import { onMounted, onUnmounted, ref, shallowRef } from 'vue';
import { loadAMap } from '@/utils/amap';
import * as Icons from '@element-plus/icons-vue'
const props = defineProps<{
  center?: [number, number];
  zoom?: number;
  pitch?: number;
  viewMode?: '2D' | '3D';
}>();
const emit = defineEmits(['map-ready']);
const mapContainer = ref<HTMLDivElement | null>(null);
const mapInstance = shallowRef<any>(null);
onMounted(async () => {
  try {
    const AMap = await loadAMap();
    if (mapContainer.value) {
      mapInstance.value = new AMap.Map(mapContainer.value, {
        viewMode: props.viewMode || '3D',
        zoom: props.zoom || 11,
        center: props.center || [117.120098, 36.651200], // Jinan default
        pitch: props.pitch || 60,
        mapStyle: 'amap://styles/darkblue',
        showBuildingBlock: true, // Enable 3D buildings
        features: ['bg', 'road', 'building', 'point'],
      });
      mapInstance.value.addControl(new AMap.ControlBar({
        position: { top: '10px', right: '10px' }
      }));
      mapInstance.value.addControl(new AMap.ToolBar({
        position: { bottom: '30px', right: '10px' }
      }));
      emit('map-ready', { AMap, map: mapInstance.value });
    }
  } catch (error) {
    console.error('AMap failed to load:', error);
  }
});
onUnmounted(() => {
  if (mapInstance.value) {
    mapInstance.value.destroy();
  }
});
defineExpose({
  getMapInstance: () => mapInstance.value
});
</script>
<template>
  <div ref="mapContainer" class="amap-container">
    <div class="amap-loading" v-if="!mapInstance">
      <el-icon class="is-loading"><Icons.Loading /></el-icon>
      <span>地图引擎加载中…</span>
    </div>
  </div>
</template>
<style scoped lang="scss">
.amap-container {
  width: 100%;
  height: 100%;
  position: relative;
  background: #0b1220;
  border-radius: inherit;
}
.amap-loading {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: #94a3b8;
  font-size: 14px;
  z-index: 10;
  background: rgba(11, 18, 32, 0.8);
  backdrop-filter: blur(4px);
}
</style>
