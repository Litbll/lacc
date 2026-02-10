<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { dronesApi } from '@/api/modules/drones'
import type { Drone } from '@/api/types'
import AMapContainer from '@/components/AMapContainer.vue'
import * as Icons from '@element-plus/icons-vue'

const drones = ref<Drone[]>([])
const markers = shallowRef<Record<number, any>>({})
let mapInstance: any = null
let AMapLib: any = null
let timer: ReturnType<typeof setInterval> | null = null

async function loadDrones() {
  try {
    drones.value = await dronesApi.list()
    updateMarkers()
  } catch (error) {
    console.error('Failed to load drones for monitor:', error)
  }
}

function onMapReady({ AMap, map }: { AMap: any; map: any }) {
  AMapLib = AMap
  mapInstance = map
  loadDrones()
  timer = setInterval(loadDrones, 10000)
}

function updateMarkers() {
  if (!mapInstance || !AMapLib) return

  drones.value.forEach((drone) => {
    if (drone.lat && drone.lng) {
      const position = [drone.lng, drone.lat]
      if (markers.value[drone.id]) {
        markers.value[drone.id].setPosition(position)
      } else {
        const marker = new AMapLib.Marker({
          position,
          title: drone.drone_code,
          map: mapInstance,
          label: {
            content: `<div class="drone-label">${drone.drone_code}</div>`,
            direction: 'top',
          },
        })

        marker.on('click', () => {
          console.log('Clicked drone:', drone.drone_code)
        })

        markers.value[drone.id] = marker
      }
    }
  })
}

onMounted(() => {
  if (!timer) {
    timer = setInterval(loadDrones, 10000)
  }
})

onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
  timer = null
})
</script>

<template>
  <div class="monitor-container">
    <div class="monitor-header glass">
      <div class="title">
        <el-icon :size="20"><Icons.Promotion /></el-icon>
        <span>无人机全域监控中心</span>
      </div>
      <div class="stats">
        <el-tag type="success" effect="dark">在线：{{ drones.length }}</el-tag>
        <el-tag type="primary" effect="dark">飞行中：{{ drones.filter((d) => d.status === 'in_flight').length }}</el-tag>
      </div>
    </div>
    
    <div class="map-wrapper">
      <AMapContainer @map-ready="onMapReady" :zoom="12" />
    </div>
  </div>
</template>

<style scoped lang="scss">
.monitor-container {
  height: calc(100vh - 110px);
  position: relative;
  display: flex;
  flex-direction: column;
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid var(--app-border);
  box-shadow: var(--shadow-lg);
}

.monitor-header {
  position: absolute;
  top: 20px;
  left: 20px;
  right: 20px;
  height: 60px;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  
  .title {
    display: flex;
    align-items: center;
    gap: 12px;
    font-weight: 800;
    font-size: 18px;
    color: #fff;
    text-shadow: 0 2px 4px rgba(0,0,0,0.5);
  }
  
  .stats {
    display: flex;
    gap: 12px;
  }
}

.map-wrapper {
  flex: 1;
  min-height: 0;
}

:deep(.drone-label) {
  background: rgba(15, 23, 42, 0.9);
  color: #fff;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
  border: 1px solid rgba(255, 255, 255, 0.2);
  transform: translateY(-5px);
}
</style>
