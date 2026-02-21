<script setup lang="ts">
import { computed, onMounted, ref, watch, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'
import * as Icons from '@element-plus/icons-vue'
import { dronesApi } from '@/api/modules/drones'
import type { Drone, DroneTelemetry } from '@/api/types'
import { connectHub, type HubSocket } from '@/realtime/ws'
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
let ws: HubSocket | null = null
let droneMarker: any = null
let trackPath: any = null
let activeRoutePath: any = null
let startMarker: any = null
let endMarker: any = null
const activeRouteData = ref<any[]>([])
const droneId = computed(() => Number(route.params.id))

function connectDroneWebSocket() {
  if (ws) ws.close()
  ws = connectHub('/ws/drones', {
    onMessage: (msg: any) => {
      if (msg.type === 'telemetry' && msg.drone_id === droneId.value) {
        const payload = msg.payload
        
        // Update drone current state
        if (drone.value) {
          drone.value.lat = payload.lat
          drone.value.lng = payload.lng
          drone.value.battery_pct = payload.battery_pct
          drone.value.altitude_m = payload.altitude_m
          drone.value.speed_mps = payload.speed_mps
          drone.value.status = 'in_flight'
        }
        
        // Push telemetry
        telemetry.value.unshift({
          id: Date.now(),
          drone_id: droneId.value,
          order_id: null,
          lat: payload.lat,
          lng: payload.lng,
          altitude_m: payload.altitude_m,
          speed_mps: payload.speed_mps,
          battery_pct: payload.battery_pct,
          temperature_c: 0,
          humidity_pct: 0,
          recorded_at: new Date().toISOString()
        })
        if (telemetry.value.length > 50) telemetry.value.pop()
        
        // Update map
        updateMapData()
      } else if (msg.type === 'route_update' && msg.drone_id === droneId.value) {
        loadActiveRoute()
      }
    }
  })
}

async function loadActiveRoute() {
  try {
    const routeData = await dronesApi.activeRoute(droneId.value)
    if (routeData && routeData.points && routeData.points.length > 0) {
      activeRouteData.value = routeData.points.map((p: any) => [p.lng, p.lat])
      updateMapData() // redraw newly loaded route
    } else {
      activeRouteData.value = []
    }
  } catch (e) {
    activeRouteData.value = []
  }
}

async function load() {
  if (!canRead.value) {
    ElMessage.warning('当前账号没有无人机查看权限')
    return
  }
  loading.value = true
  try {
    drone.value = await dronesApi.get(droneId.value)
    telemetry.value = await dronesApi.telemetry(droneId.value)
    await loadActiveRoute()
    
    updateMapData()
    connectDroneWebSocket()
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
const statusMap: Record<string, { label: string; type: string }> = {
  idle: { label: '空闲', type: 'info' },
  in_flight: { label: '飞行中', type: 'success' },
  maintenance: { label: '维修中', type: 'warning' },
  offline: { label: '离线', type: 'info' },
}
function statusTag(status: string) {
  return statusMap[status] || { label: status, type: 'info' }
}
function updateMapData() {
  if (!mapInstance || !amapLib || !drone.value) return
  const position = [drone.value.lng, drone.value.lat]
  if (!droneMarker) {
    droneMarker = new amapLib.Marker({
      position,
      content: `
        <div class="drone-marker-custom ${drone.value.status}">
          <div class="marker-glow"></div>
          <div class="minimalist-drone">
            <svg viewBox="0 0 100 100" class="drone-svg">
              <circle cx="50" cy="50" r="15" class="drone-hub" />
              <line x1="20" y1="20" x2="80" y2="80" class="drone-arm" />
              <line x1="80" y1="20" x2="20" y2="80" class="drone-arm" />
              <circle cx="20" cy="20" r="8" class="drone-rotor" />
              <circle cx="80" cy="20" r="8" class="drone-rotor" />
              <circle cx="20" cy="80" r="8" class="drone-rotor" />
              <circle cx="80" cy="80" r="8" class="drone-rotor" />
            </svg>
          </div>
        </div>
      `,
      offset: new amapLib.Pixel(-20, -20),
      title: drone.value.drone_code,
    })
    mapInstance.add(droneMarker)
  } else {
    droneMarker.setPosition(position)
    droneMarker.setContent(`
      <div class="drone-marker-custom ${drone.value.status}">
        <div class="marker-glow"></div>
        <div class="minimalist-drone">
          <svg viewBox="0 0 100 100" class="drone-svg">
            <circle cx="50" cy="50" r="15" class="drone-hub" />
            <line x1="20" y1="20" x2="80" y2="80" class="drone-arm" />
            <line x1="80" y1="20" x2="20" y2="80" class="drone-arm" />
            <circle cx="20" cy="20" r="8" class="drone-rotor" />
            <circle cx="80" cy="20" r="8" class="drone-rotor" />
            <circle cx="20" cy="80" r="8" class="drone-rotor" />
            <circle cx="80" cy="80" r="8" class="drone-rotor" />
          </svg>
        </div>
      </div>
    `)
  }
  const sortedTelemetry = [...telemetry.value]
    .sort((a, b) => new Date(a.recorded_at).getTime() - new Date(b.recorded_at).getTime())
    .filter((t) => t.lng != null && t.lat != null)
  const simplifiedPath: any[] = []
  if (sortedTelemetry.length > 0) {
    simplifiedPath.push([sortedTelemetry[0]!.lng, sortedTelemetry[0]!.lat])
    let lastPoint = sortedTelemetry[0]!
    for (let i = 1; i < sortedTelemetry.length; i++) {
      const curr = sortedTelemetry[i]!
      if (curr.lng != null && curr.lat != null && lastPoint.lng != null && lastPoint.lat != null) {
        const dist = Math.sqrt(Math.pow(curr.lng - lastPoint.lng, 2) + Math.pow(curr.lat - lastPoint.lat, 2))
        if (dist > 0.0005 || i === sortedTelemetry.length - 1) { 
          simplifiedPath.push([curr.lng, curr.lat])
          lastPoint = curr
        }
      }
    }
  }
  if (simplifiedPath.length > 0) {
    if (!trackPath) {
      trackPath = new amapLib.Polyline({
        path: simplifiedPath,
        showDir: true,
        strokeColor: '#3b82f6',
        strokeOpacity: 0.8,
        strokeWeight: 6,
        strokeStyle: 'solid',
        lineJoin: 'round',
        lineCap: 'round',
      })
      mapInstance.add(trackPath)
    } else {
      trackPath.setPath(simplifiedPath)
    }
    const startPoint = simplifiedPath[0]
    const endPoint = simplifiedPath[simplifiedPath.length - 1]
    if (!startMarker) {
      startMarker = new amapLib.Marker({
        position: startPoint,
        content: '<div style="width:12px; height:12px; background:#10b981; border:2px solid #fff; border-radius:50%; box-shadow:0 0 10px rgba(16,185,129,0.5);"></div>',
        offset: new amapLib.Pixel(-6, -6),
        title: '起点',
      })
      mapInstance.add(startMarker)
    } else {
      startMarker.setPosition(startPoint)
    }
    
    // Draw Active Route (Pre-flight Planning)
    if (activeRouteData.value.length > 0) {
      if (!activeRoutePath) {
        activeRoutePath = new amapLib.Polyline({
          path: activeRouteData.value,
          strokeColor: '#8b5cf6', // purple 
          strokeWeight: 5,
          isOutline: true,
          outlineColor: 'rgba(255,255,255,0.4)',
          lineJoin: 'round',
          showDir: true,
          strokeStyle: 'dashed',
          dashArray: [10, 5]
        })
        mapInstance.add(activeRoutePath)
      } else {
        activeRoutePath.setPath(activeRouteData.value)
      }
    } else if (activeRoutePath) {
      mapInstance.remove(activeRoutePath)
      activeRoutePath = null
    }

    if (!endMarker) {
      endMarker = new amapLib.Marker({
        position: endPoint,
        content: '<div style="width:12px; height:12px; background:#f43f5e; border:2px solid #fff; border-radius:50%; box-shadow:0 0 10px rgba(244,63,94,0.5);"></div>',
        offset: new amapLib.Pixel(-6, -6),
        title: '当前定位',
      })
      mapInstance.add(endMarker)
    } else {
      endMarker.setPosition(endPoint)
    }
  }
  mapInstance.setCenter(position)
}
watch(() => drone.value?.id, (newId, oldId) => {
  if (newId !== oldId) load()
})
onMounted(load)
onBeforeUnmount(() => {
  if (ws) ws.close()
})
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
            <el-tag :type="statusTag(drone.status).type" effect="light">{{ statusTag(drone.status).label }}</el-tag>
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
:deep(.drone-marker-custom) {
  width: 40px; height: 40px;
  display: flex; align-items: center; justify-content: center;
  position: relative;
  .marker-glow {
    position: absolute; inset: 0;
    background: rgba(56, 189, 248, 0.3);
    border-radius: 50%;
    filter: blur(6px);
    animation: marker-pulse 2s infinite;
  }
  .minimalist-drone {
    width: 100%; height: 100%;
    z-index: 2;
    display: flex; align-items: center; justify-content: center;
  }
  .drone-svg {
    width: 32px; height: 32px;
    stroke: #38bdf8;
    stroke-width: 6;
    fill: none;
    filter: drop-shadow(0 0 5px rgba(56, 189, 248, 0.8));
    .drone-hub { fill: #38bdf8; stroke: none; }
    .drone-rotor { fill: rgba(15, 23, 42, 0.9); stroke-width: 4; }
  }
  &.idle, &.ready { 
    .marker-glow { background: rgba(255, 255, 255, 0.4); } 
    .drone-svg { 
      stroke: #ffffff; 
      filter: drop-shadow(0 0 5px rgba(255, 255, 255, 0.8));
      .drone-hub { fill: #ffffff; }
    }
  }
  &.in_flight, &.executing { 
    .marker-glow { background: rgba(16, 185, 129, 0.4); } 
    .drone-svg { 
      stroke: #10b981; 
      filter: drop-shadow(0 0 5px rgba(16, 185, 129, 0.8));
      .drone-hub { fill: #10b981; }
    }
  }
  &.offline, &.fault, &.low_battery { 
    .marker-glow { background: rgba(239, 68, 68, 0.4); } 
    .drone-svg { 
      stroke: #ef4444; 
      filter: drop-shadow(0 0 5px rgba(239, 68, 68, 0.8));
      .drone-hub { fill: #ef4444; }
    }
  }
  &.maintenance {
    .marker-glow { display: none; }
    .drone-svg {
      stroke: #94a3b8;
      filter: none;
      .drone-hub { fill: #94a3b8; }
    }
  }
}
@keyframes marker-pulse {
  0% { transform: scale(0.8); opacity: 0.6; }
  100% { transform: scale(1.8); opacity: 0; }
}
</style>
