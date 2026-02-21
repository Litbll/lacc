<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { dronesApi } from '@/api/modules/drones'
import { dashboardApi } from '@/api/modules/dashboard'
import type { Drone } from '@/api/types'
import { connectHub, type HubSocket } from '@/realtime/ws'
import AMapContainer from '@/components/AMapContainer.vue'
import DroneStatusCard from '@/components/DroneStatusCard.vue'
import * as Icons from '@element-plus/icons-vue'
import { usePermissions } from '@/composables/usePermissions'
import { ElMessage, ElNotification } from 'element-plus'
const drones = ref<Drone[]>([])
const activeDroneId = ref<number | null>(null)
const markers = shallowRef<Record<number, any>>({})
const routeLines = shallowRef<Record<number, any>>({})
const activeRoutes = shallowRef<Record<number, any>>({})
const heatmapLayer = shallowRef<any>(null)
const mouseTool = shallowRef<any>(null)
let ws: HubSocket | null = null
let mapInstance: any = null
let AMapLib: any = null
let heatmapTimer: ReturnType<typeof setInterval> | null = null
let isFirstLoad = true
const { can } = usePermissions()
const canRead = computed(() => can('drone:read'))
const isDispatchMode = ref(false)
const isFenceMode = ref(false)
const isFpvMode = ref(false)
const routeColors = [
  '#00f2ff', '#7000ff', '#ff00c8', '#ffeb00', '#00ff41', '#ff5a00'
]
function getRouteColor(id: number) {
  return routeColors[id % routeColors.length]
}
async function loadDrones() {
  if (!canRead.value) return
  try {
    const data = await dronesApi.list()
    drones.value = data
    updateMapElements()
    
    if (isFirstLoad && data.length > 0 && mapInstance) {
      const active = data.find(d => ['in_flight', 'dispatched', 'in_transit'].includes(d.status)) || data[0]
      if (active && active.lng && active.lat) {
        mapInstance.setZoomAndCenter(14, [active.lng, active.lat])
      }
      isFirstLoad = false
    }
    
    // Fetch active routes for drones waiting or flying
    for (const d of data) {
      if (['dispatched', 'in_flight', 'in_transit'].includes(d.status)) {
        loadActiveRoute(d.id)
      }
    }
  } catch (error) {
    console.error('Failed to load drones:', error)
  }
}

async function loadActiveRoute(id: number) {
  try {
    const routeData = await dronesApi.activeRoute(id)
    if (routeData && routeData.points && routeData.points.length > 0) {
      activeRoutes.value[id] = routeData.points.map((p: any) => [p.lng, p.lat])
      drawRouteLine(id)
    }
  } catch (error) {
    console.log('No active route found for drone', id)
  }
}

function connectDroneWebSocket() {
  ws = connectHub('/ws/drones', {
    onMessage: (msg: any) => {
      if (msg.type === 'telemetry') {
        const droneId = msg.drone_id
        const telemetry = msg.payload
        
        // Update local drone state
        const idx = drones.value.findIndex(d => d.id === droneId)
        if (idx !== -1) {
          drones.value[idx]!.lat = telemetry.lat
          drones.value[idx]!.lng = telemetry.lng
          drones.value[idx]!.altitude_m = telemetry.altitude_m
          drones.value[idx]!.speed_mps = telemetry.speed_mps
          drones.value[idx]!.battery_pct = telemetry.battery_pct
          drones.value[idx]!.temperature_c = telemetry.temperature_c
          drones.value[idx]!.humidity_pct = telemetry.humidity_pct
          drones.value[idx]!.status = 'in_flight' 
        }
        
        // Smoothly update marker position
        if (markers.value[droneId]) {
          markers.value[droneId].setPosition([telemetry.lng, telemetry.lat])
        }
        
        // FPV Tracking Camera Lock
        if (isFpvMode.value && activeDroneId.value === droneId && mapInstance) {
           mapInstance.setCenter([telemetry.lng, telemetry.lat]);
           // Optionally adjust rotation/heading based on drone direction, 
           // here we just lock the center for an FPV anchor feel.
        }
        
      } else if (msg.type === 'route_update') {
        const droneId = msg.drone_id
        loadActiveRoute(droneId)
      }
    }
  })
}

async function loadHeatmapData() {
  if (!mapInstance || !heatmapLayer.value) return
  try {
    const res = await dashboardApi.metrics()
    const points = res.top?.order_heat_points || []
    const heatmapData = points.map((p: any) => ({
      lng: p.lng,
      lat: p.lat,
      count: 1
    }))
    heatmapLayer.value.setDataSet({
      data: heatmapData,
      max: 5
    })
  } catch (error) {
    console.error('Heatmap load failed:', error)
  }
}
function onMapReady({ AMap, map }: { AMap: any; map: any }) {
  AMapLib = AMap
  mapInstance = map
  loadDrones()
  map.plugin(['AMap.HeatMap'], () => {
    heatmapLayer.value = new AMap.HeatMap(map, {
      radius: 25,
      opacity: [0, 0.8],
      gradient: {
        0.5: 'blue',
        0.65: 'rgb(117,248,253)',
        0.7: 'rgb(28,149,232)',
        0.9: 'rgb(100,0,255)',
        1.0: 'magenta'
      }
    })
    loadHeatmapData()
  })
  map.plugin(['AMap.MouseTool'], () => {
    mouseTool.value = new AMap.MouseTool(map)
    mouseTool.value.on('draw', (e: any) => {
      ElMessage.success('禁飞区保存成功')
      console.log('Fencing shape:', e.obj.getPath())
    })
  })
  map.on('click', (e: any) => {
    if (isDispatchMode.value && activeDroneId.value) {
      handleManualDispatch(activeDroneId.value, e.lnglat.lat, e.lnglat.lng)
    }
  })
  
  connectDroneWebSocket()

  heatmapTimer = setInterval(loadHeatmapData, 300000) 
}
function updateMapElements() {
  if (!mapInstance || !AMapLib) return
  drones.value.forEach((drone) => {
    if (!drone.lat || !drone.lng) return
    const pos = [drone.lng, drone.lat]
    if (markers.value[drone.id]) {
      markers.value[drone.id].setPosition(pos)
    } else {
      const marker = new AMapLib.Marker({
        position: pos,
        content: `
          <div class="drone-marker-custom ${drone.status}">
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
        offset: new AMapLib.Pixel(-15, -15),
        map: mapInstance
      })
      marker.on('click', () => {
        activeDroneId.value = drone.id
        // Focus camera on clicking marker
        mapInstance.setZoomAndCenter(16, pos, false, 1000)
      })
      markers.value[drone.id] = marker
    }
    if (drone.status === 'in_flight' || drone.status === 'dispatched') {
      if (activeRoutes.value[drone.id]) drawRouteLine(drone.id)
    } else {
      removeRouteLine(drone.id)
    }
  })
}
function drawRouteLine(id: number) {
  if (!activeRoutes.value[id]) return

  if (!routeLines.value[id]) {
    routeLines.value[id] = new AMapLib.Polyline({
      path: activeRoutes.value[id],
      strokeColor: getRouteColor(id),
      strokeWeight: 8, // Thicker to highlight in 3D
      isOutline: true,
      outlineColor: 'rgba(255,255,255,0.6)',
      lineJoin: 'round',
      map: mapInstance,
      showDir: true,
      dirImg: 'https://a.amap.com/jsapi_demos/static/images/mass_clear.png',
    })
  } else {
    routeLines.value[id].setPath(activeRoutes.value[id])
  }
}
function removeRouteLine(id: number) {
  if (routeLines.value[id]) {
    routeLines.value[id].setMap(null)
    delete routeLines.value[id]
  }
}
async function handleManualDispatch(droneId: number, lat: number, lng: number) {
  try {
    const drone = drones.value.find(d => d.id === droneId)
    if (!drone) return
    await dronesApi.manualDispatch(droneId, { lat, lng })
    ElNotification({
      title: '指令已下达',
      message: `无人机 ${drone.drone_code} 正在飞往指定坐标`,
      type: 'success',
      position: 'bottom-right'
    })
    isDispatchMode.value = false
  } catch (err: any) {
    ElMessage.error('指派失败: ' + err.message)
  }
}
function toggleFenceDraw() {
  if (!mouseTool.value) return
  isFenceMode.value = !isFenceMode.value
  if (isFenceMode.value) {
    mouseTool.value.polygon({
      fillColor: '#ef4444',
      fillOpacity: 0.3,
      strokeColor: '#ef4444',
      strokeWeight: 2
    })
    ElMessage.info('请在地图上点击绘制禁飞区（双击结束）')
  } else {
    mouseTool.value.close(false)
  }
}
onMounted(() => {
  // Load initially
})
onBeforeUnmount(() => {
  if (ws) ws.close()
  if (heatmapTimer) clearInterval(heatmapTimer)
})
</script>
<template>
  <div class="monitor-container dark-theme">
    <div class="map-wrapper">
      <AMapContainer @map-ready="onMapReady" :zoom="13" view-mode="3D" :pitch="45" />
    </div>
    <div class="overlay-header glass">
      <div class="brand">
        <el-icon class="pulse"><Icons.Promotion /></el-icon>
        <span class="title">无人机全域指挥控制中心</span>
      </div>
      <div class="tools">
        <el-button 
          :type="isFenceMode ? 'danger' : 'default'" 
          :icon="Icons.Lock" 
          circle 
          @click="toggleFenceDraw" 
          title="电子围栏"
        />
        <el-divider direction="vertical" />
        <div class="status-summary">
          <span class="stat">在线: <b>{{ drones.length }}</b></span>
          <span class="stat">飞行: <b class="glow-text">{{ drones.filter(d => d.status === 'in_flight').length }}</b></span>
        </div>
      </div>
    </div>
    <div class="overlay-sidebar glass">
      <div class="sidebar-header">
        <el-icon><Icons.Operation /></el-icon>
        <span>机队实时状态</span>
      </div>
      <div class="drone-list scrollbar-hidden">
        <DroneStatusCard 
          v-for="drone in drones" 
          :key="drone.id" 
          :drone="drone" 
          :active="activeDroneId === drone.id"
          @click="activeDroneId = drone.id"
        />
      </div>
    </div>
    <div class="overlay-inspector glass" v-if="activeDroneId">
      <div class="inspector-header">
        <div class="drone-code">
          {{ drones.find(d => d.id === activeDroneId)?.drone_code }}
          <el-button :icon="Icons.Close" link @click="activeDroneId = null" />
        </div>
      </div>
      <div class="control-actions">
        <el-button 
          class="dispatch-btn"
          :type="isFpvMode ? 'success' : 'primary'"
          @click="isFpvMode = !isFpvMode"
        >
          <el-icon class="el-icon--left"><Icons.VideoCameraFilled /></el-icon>
          {{ isFpvMode ? '退出 FPV 跟随' : '进入 FPV 跟随' }}
        </el-button>
        <el-button 
          class="dispatch-btn"
          :type="isDispatchMode ? 'primary' : 'default'"
          :loading="isDispatchMode"
          @click="isDispatchMode = !isDispatchMode"
        >
          {{ isDispatchMode ? '点击地图指派...' : '远程指派' }}
        </el-button>
        <el-button :icon="Icons.Back" type="warning" plain class="dispatch-btn">强制返航</el-button>
      </div>
    </div>
  </div>
</template>
<style scoped lang="scss">
.monitor-container {
  height: calc(100vh - 110px);
  position: relative;
  border-radius: 24px;
  overflow: hidden;
  background: #020617;
  color: #f8fafc;
}
.map-wrapper {
  position: absolute;
  inset: 0;
}
.glass {
  background: rgba(15, 23, 42, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
}
.overlay-header {
  position: absolute;
  top: 24px;
  left: 24px;
  right: 24px;
  height: 64px;
  border-radius: 16px;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  .brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1px;
    background: linear-gradient(135deg, #fff, #a5b4fc);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 0 20px rgba(165, 180, 252, 0.3);
    .pulse {
      font-size: 24px;
      color: #38bdf8;
      animation: marker-pulse 2s infinite;
    }
  }
  .tools {
    display: flex;
    align-items: center;
    gap: 16px;
    .status-summary {
      display: flex;
      gap: 16px;
      font-size: 14px;
      color: #94a3b8;
      b { color: #f8fafc; }
      .glow-text { color: #38bdf8; text-shadow: 0 0 10px rgba(56, 189, 248, 0.5); }
    }
  }
}
.overlay-sidebar {
  position: absolute;
  top: 104px;
  left: 24px;
  bottom: 24px;
  width: 320px;
  border-radius: 20px;
  z-index: 10;
  display: flex;
  flex-direction: column;
  padding: 20px;
  .sidebar-header {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    margin-bottom: 20px;
    color: #cbd5e1;
    font-size: 16px;
  }
  .drone-list {
    flex: 1;
    overflow-y: auto;
    padding-right: 4px;
    &::-webkit-scrollbar { width: 0; }
  }
}
.overlay-inspector {
  position: absolute;
  bottom: 24px;
  right: 24px;
  width: 400px;
  border-radius: 20px;
  z-index: 10;
  padding: 24px;
  animation: slideInRight 0.4s ease-out;
  .inspector-header {
    margin-bottom: 20px;
    .drone-code {
      font-size: 22px;
      font-weight: 800;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
  }
  .control-actions {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    .dispatch-btn {
      height: 48px;
      border-radius: 12px;
      font-weight: 700;
    }
  }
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
@keyframes slideInRight {
  from { transform: translateX(50px); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}
</style>
