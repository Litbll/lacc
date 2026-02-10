<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'
import * as Icons from '@element-plus/icons-vue'

import { dronesApi } from '@/api/modules/drones'
import type { Drone, DroneTelemetry } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
import AMapContainer from '@/components/AMapContainer.vue'

const route = useRoute()

const loading = ref(false)
const drone = ref<Drone | null>(null)
const telemetry = ref<DroneTelemetry[]>([])
const { can } = usePermissions()
const canRead = computed(() => can('drone:read'))
let amapLib: any = null
let mapInstance: any = null
let droneMarker: any = null
let trackPath: any = null

const droneId = computed(() => Number(route.params.id))

async function load() {
  if (!canRead.value) {
    ElMessage.warning('当前账号没有无人机查看权限')
    return
  }
  loading.value = true
  try {
    drone.value = await dronesApi.get(droneId.value)
    telemetry.value = await dronesApi.telemetry(droneId.value)
    updateMapData()
  } catch (e: any) {
    ElMessage.error('加载无人机数据失败')
  } finally {
    loading.value = false
  }
}

function onMapReady({ AMap, map }: { AMap: any; map: any }) {
  amapLib = AMap
  mapInstance = map
  updateMapData()
}

function statusTagType(status: string) {
  if (status === 'in_flight') return 'success'
  if (status === 'maintenance') return 'warning'
  if (status === 'offline') return 'info'
  return 'info'
}

function updateMapData() {
  if (!mapInstance || !amapLib || !drone.value) return

  const position = [drone.value.lng, drone.value.lat]

  if (!droneMarker) {
    droneMarker = new amapLib.Marker({
      position,
      icon: new amapLib.Icon({
        size: new amapLib.Size(40, 40),
        image: 'https://a.amap.com/jsapi_demos/static/demo-center/icons/dir-marker.png',
        imageSize: new amapLib.Size(40, 40),
      }),
      offset: new amapLib.Pixel(-20, -20),
    })
    mapInstance.add(droneMarker)
  } else {
    droneMarker.setPosition(position)
  }

  const path = telemetry.value
    .filter((t) => t.lng && t.lat)
    .map((t) => [t.lng, t.lat])

  if (path.length > 0) {
    if (!trackPath) {
      trackPath = new amapLib.Polyline({
        path,
        strokeColor: '#3366FF',
        strokeWeight: 5,
        strokeStyle: 'solid',
      })
      mapInstance.add(trackPath)
    } else {
      trackPath.setPath(path)
    }
  }

  mapInstance.setCenter(position)
}

watch(() => drone.value, updateMapData, { deep: true })
watch(() => telemetry.value, updateMapData, { deep: true })

onMounted(load)
</script>

<template>
  <el-card v-loading="loading" class="card premium-card">
    <template #header>
      <div class="header">
        <div class="title">无人机详情</div>
        <el-button :icon="Icons.Refresh" circle @click="load" />
      </div>
    </template>

    <div class="detail-grid">
      <div class="detail-info">
        <el-descriptions v-if="drone" :column="2" border>
          <el-descriptions-item label="编号">{{ drone.drone_code }}</el-descriptions-item>
          <el-descriptions-item label="S/N 码">{{ drone.sn_code }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="statusTagType(drone.status)" effect="light">{{ drone.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前电量">
            <el-progress
              :percentage="drone.battery_pct || 0"
              :status="drone.battery_pct && drone.battery_pct < 20 ? 'exception' : 'success'"
            />
          </el-descriptions-item>
          <el-descriptions-item label="载重(kg)">{{ drone.payload_capacity_kg ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="当前坐标">{{ drone.lat ?? '-' }}, {{ drone.lng ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="最后在线">{{ drone.last_seen_at ?? '-' }}</el-descriptions-item>
        </el-descriptions>

        <div class="split-y" />

        <el-card shadow="never" class="telemetry-panel">
          <template #header>
            <div class="sub-title">最近 50 条遥测</div>
          </template>
          <el-table :data="telemetry" height="300" size="small">
            <el-table-column prop="recorded_at" label="时间" width="160" />
            <el-table-column prop="lat" label="纬度" />
            <el-table-column prop="lng" label="经度" />
            <el-table-column prop="battery_pct" label="电量" width="70" />
          </el-table>
        </el-card>
      </div>

      <div class="detail-map">
        <AMapContainer
          :zoom="14"
          :center="[drone?.lng || 116.397, drone?.lat || 39.909]"
          @map-ready="onMapReady"
        />
      </div>
    </div>
  </el-card>
</template>

<style scoped lang="scss">
.card {
  height: calc(100vh - 110px);
  display: flex;
  flex-direction: column;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.title {
  font-weight: 800;
}
.detail-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 20px;
  height: 100%;
}
.detail-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.detail-map {
  height: 100%;
  border-radius: 14px;
  overflow: hidden;
  border: 1px solid rgba(15, 23, 42, 0.08);
}
.split-y {
  height: 1px;
  background: rgba(15, 23, 42, 0.05);
}
.telemetry-panel {
  border-radius: 12px;
}
.sub-title {
  font-weight: 600;
}
</style>
