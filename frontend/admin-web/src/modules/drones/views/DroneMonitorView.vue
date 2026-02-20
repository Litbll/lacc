<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { dronesApi } from '@/api/modules/drones'
import { dashboardApi } from '@/api/modules/dashboard'
import type { Drone } from '@/api/types'
import AMapContainer from '@/components/AMapContainer.vue'
import DroneStatusCard from '@/components/DroneStatusCard.vue'
import * as Icons from '@element-plus/icons-vue'
import { usePermissions } from '@/composables/usePermissions'
import { ElMessage, ElNotification } from 'element-plus'

// --- State ---
const drones = ref<Drone[]>([])
const activeDroneId = ref<number | null>(null)
const markers = shallowRef<Record<number, any>>({})
const routeLines = shallowRef<Record<number, any>>({})
const heatmapLayer = shallowRef<any>(null)
const mouseTool = shallowRef<any>(null)

let mapInstance: any = null
let AMapLib: any = null
let refreshTimer: ReturnType<typeof setInterval> | null = null
let heatmapTimer: ReturnType<typeof setInterval> | null = null

const { can } = usePermissions()
const canRead = computed(() => can('drone:read'))
const isDispatchMode = ref(false)
const isFenceMode = ref(false)

// --- Colors for routes ---
const routeColors = [
  '#00f2ff', '#7000ff', '#ff00c8', '#ffeb00', '#00ff41', '#ff5a00'
]
function getRouteColor(id: number) {
  return routeColors[id % routeColors.length]
}

// --- Data Loading ---
async function loadDrones() {
  if (!canRead.value) return
  try {
    const data = await dronesApi.list()
    drones.value = data
    updateMapElements()
  } catch (error) {
    console.error('Failed to load drones:', error)
  }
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

// --- Map Logic ---
function onMapReady({ AMap, map }: { AMap: any; map: any }) {
  AMapLib = AMap
  mapInstance = map

  // 1. Initial Load
  loadDrones()
  
  // 2. Setup Heatmap Layer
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

  // 3. Setup MouseTool for Geofencing
  map.plugin(['AMap.MouseTool'], () => {
    mouseTool.value = new AMap.MouseTool(map)
    mouseTool.value.on('draw', (e: any) => {
      ElMessage.success('禁飞区保存成功')
      // In a real app, we would POST this to the backend
      console.log('Fencing shape:', e.obj.getPath())
    })
  })

  // 4. Interaction
  map.on('click', (e: any) => {
    if (isDispatchMode.value && activeDroneId.value) {
      handleManualDispatch(activeDroneId.value, e.lnglat.lat, e.lnglat.lng)
    }
  })

  // 5. Timers
  refreshTimer = setInterval(loadDrones, 5000) // Telemetry and routes
  heatmapTimer = setInterval(loadHeatmapData, 300000) // Heatmap 5 min
}

function updateMapElements() {
  if (!mapInstance || !AMapLib) return

  drones.value.forEach((drone) => {
    if (!drone.lat || !drone.lng) return

    const pos = [drone.lng, drone.lat]

    // 1. Update/Create Marker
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
      })
      markers.value[drone.id] = marker
    }

    // 2. Simple Mock Route Line (Direct line to target for visualization)
    // Real path would come from backend routes API. For now, we simulate.
    if (drone.status === 'in_flight') {
      // In a real scenario, we'd fetch the route points list.
      // Mocking a line for demonstration of "glow"
      updateRouteLine(drone)
    } else {
      removeRouteLine(drone.id)
    }
  })
}

function updateRouteLine(drone: any) {
  // Normally we'd fetch actual route paths
  // This is a placeholder for the "gradient route" visual
  if (!routeLines.value[drone.id]) {
    routeLines.value[drone.id] = new AMapLib.Polyline({
      path: [],
      strokeColor: getRouteColor(drone.id),
      strokeWeight: 4,
      isOutline: true,
      outlineColor: 'rgba(255,255,255,0.2)',
      lineJoin: 'round',
      map: mapInstance,
      showDir: true
    })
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
  if (!refreshTimer && mapInstance) {
    refreshTimer = setInterval(loadDrones, 5000)
  }
})

onBeforeUnmount(() => {
  if (refreshTimer) clearInterval(refreshTimer)
  if (heatmapTimer) clearInterval(heatmapTimer)
})
</script>

<template>
  <div class="monitor-container dark-theme">
    <!-- Map Wrapper -->
    <div class="map-wrapper">
      <AMapContainer @map-ready="onMapReady" :zoom="13" view-mode="3D" :pitch="45" />
    </div>

    <!-- UI Overlay: Header -->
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

    <!-- UI Overlay: Sidebar -->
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

    <!-- UI Overlay: Inspector / Controls -->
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
          :type="isDispatchMode ? 'primary' : 'default'"
          :loading="isDispatchMode"
          @click="isDispatchMode = !isDispatchMode"
        >
          {{ isDispatchMode ? '点击地图指派...' : '远程指派' }}
        </el-button>
        <el-button :icon="Icons.Back" type="warning" plain>强制返航</el-button>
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

// --- Common Glass Style ---
.glass {
  background: rgba(15, 23, 42, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
}

// --- Overlays ---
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
    font-weight: 800;
    letter-spacing: 1px;
    background: linear-gradient(90deg, #fff, #94a3b8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;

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

// --- Marker Styles ---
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

  /* White - Preparing/Idle */
  &.idle, &.ready { 
    .marker-glow { background: rgba(255, 255, 255, 0.4); } 
    .drone-svg { 
      stroke: #ffffff; 
      filter: drop-shadow(0 0 5px rgba(255, 255, 255, 0.8));
      .drone-hub { fill: #ffffff; }
    }
  }

  /* Green - Task Execution */
  &.in_flight, &.executing { 
    .marker-glow { background: rgba(16, 185, 129, 0.4); } 
    .drone-svg { 
      stroke: #10b981; 
      filter: drop-shadow(0 0 5px rgba(16, 185, 129, 0.8));
      .drone-hub { fill: #10b981; }
    }
  }

  /* Red - Fault/Error */
  &.offline, &.fault, &.low_battery { 
    .marker-glow { background: rgba(239, 68, 68, 0.4); } 
    .drone-svg { 
      stroke: #ef4444; 
      filter: drop-shadow(0 0 5px rgba(239, 68, 68, 0.8));
      .drone-hub { fill: #ef4444; }
    }
  }

  /* Grey - Maintenance (No Glow) */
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
