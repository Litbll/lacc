<script setup lang="ts">
import { computed } from 'vue'
import type { Drone } from '@/api/types'
import * as Icons from '@element-plus/icons-vue'
const props = defineProps<{
  drone: Drone
  active?: boolean
}>()
const statusType = computed(() => {
  switch (props.drone.status) {
    case 'idle': return 'success'
    case 'in_flight': return 'primary'
    case 'assigned': return 'warning'
    default: return 'info'
  }
})
const statusLabel = computed(() => {
  switch (props.drone.status) {
    case 'idle': return '待命'
    case 'in_flight': return '飞行中'
    case 'assigned': return '已指派'
    case 'maintenance': return '维护中'
    default: return '离线'
  }
})
const batteryColor = computed(() => {
  const pct = props.drone.battery_pct ?? 0
  if (pct > 60) return '#10b981'
  if (pct > 20) return '#f59e0b'
  return '#ef4444'
})
</script>
<template>
  <div class="drone-card" :class="{ active }">
    <div class="drone-card__header">
      <div class="drone-info">
        <span class="code">{{ drone.drone_code }}</span>
        <el-tag :type="statusType" size="small" effect="dark" round>
          {{ statusLabel }}
        </el-tag>
      </div>
      <div class="battery-section">
        <span class="pct">{{ drone.battery_pct }}%</span>
        <div class="battery-bar">
          <div 
            class="battery-fill" 
            :style="{ width: drone.battery_pct + '%', backgroundColor: batteryColor }"
          ></div>
        </div>
      </div>
    </div>
    <div class="drone-card__body">
      <div class="stat-item">
        <el-icon><Icons.Top /></el-icon>
        <span class="val">{{ drone.altitude_m?.toFixed(1) || 0 }}m</span>
        <span class="label">高度</span>
      </div>
      <div class="stat-item">
        <el-icon><Icons.Odometer /></el-icon>
        <span class="val">{{ drone.speed_mps?.toFixed(1) || 0 }}m/s</span>
        <span class="label">速度</span>
      </div>
      <div class="stat-item" v-if="drone.temperature_c !== undefined">
        <el-icon><Icons.Sunny /></el-icon>
        <span class="val">{{ drone.temperature_c.toFixed(1) }}℃</span>
        <span class="label">温控</span>
      </div>
      <div class="stat-item" v-if="drone.humidity_pct !== undefined">
        <el-icon><Icons.Pouring /></el-icon>
        <span class="val">{{ drone.humidity_pct }}%</span>
        <span class="label">湿度</span>
      </div>
    </div>
    <div class="drone-card__health" v-if="drone.total_flight_distance_m !== undefined || drone.flight_cycles !== undefined">
      <div class="health-meta">
        <span class="val">{{ (drone.total_flight_distance_m! / 1000).toFixed(0) }} km</span>
        <span class="label">总里程</span>
      </div>
      <el-divider direction="vertical" />
      <div class="health-meta">
        <span class="val">{{ drone.flight_cycles }} 次</span>
        <span class="label">循环</span>
      </div>
      <el-divider direction="vertical" />
      <div class="health-meta" :class="drone.status === 'maintenance' ? 'text-danger' : 'text-success'">
        <el-icon><Icons.Warning v-if="drone.status === 'maintenance'" /><Icons.Select v-else /></el-icon>
        <span class="label">{{ drone.status === 'maintenance' ? '需保养' : '健康' }}</span>
      </div>
    </div>
    <div class="drone-card__footer" v-if="drone.status === 'in_flight'">
      <div class="mission-indicator">
        <div class="pulse-dot"></div>
        <span>执行任务中...</span>
      </div>
    </div>
  </div>
</template>
<style scoped lang="scss">
.drone-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  padding: 12px;
  margin-bottom: 12px;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  &:hover {
    background: rgba(255, 255, 255, 0.08);
    transform: translateX(4px);
    border-color: var(--el-color-primary-light-5);
  }
  &.active {
    background: rgba(var(--el-color-primary-rgb), 0.15);
    border-color: var(--el-color-primary);
    box-shadow: 0 0 15px rgba(var(--el-color-primary-rgb), 0.3);
  }
  &__header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    .drone-info {
      display: flex;
      flex-direction: column;
      gap: 4px;
      .code {
        font-weight: 700;
        color: #fff;
        font-size: 15px;
      }
    }
    .battery-section {
      text-align: right;
      .pct {
        font-size: 12px;
        color: #94a3b8;
        font-weight: 600;
      }
      .battery-bar {
        width: 40px;
        height: 4px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 2px;
        margin-top: 2px;
        overflow: hidden;
        .battery-fill {
          height: 100%;
          transition: width 0.5s ease;
        }
      }
    }
  }
  &__body {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding: 8px 0;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    .stat-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
      .el-icon {
        font-size: 16px;
        color: var(--el-color-primary-light-3);
      }
      .val {
        font-size: 14px;
        font-weight: 600;
        color: #e2e8f0;
      }
      .label {
        font-size: 10px;
        color: #64748b;
        text-transform: uppercase;
      }
    }
  }
  &__health {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 12px;
    background: rgba(0, 0, 0, 0.2);
    border-radius: 8px;
    margin-top: 8px;
    .health-meta {
      display: flex;
      align-items: center;
      gap: 4px;
      .val {
        font-size: 13px;
        font-weight: 700;
        color: #e2e8f0;
      }
      .label {
        font-size: 11px;
        color: #94a3b8;
      }
      &.text-danger { color: #ef4444; .label { color: #ef4444; } }
      &.text-success { color: #10b981; .label { color: #10b981; } }
    }
  }
  &__footer {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    .mission-indicator {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      color: var(--el-color-primary-light-3);
      .pulse-dot {
        width: 6px;
        height: 6px;
        background: var(--el-color-primary);
        border-radius: 50%;
        box-shadow: 0 0 0 rgba(var(--el-color-primary-rgb), 0.4);
        animation: pulse 2s infinite;
      }
    }
  }
}
@keyframes pulse {
  0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(var(--el-color-primary-rgb), 0.7); }
  70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(var(--el-color-primary-rgb), 0); }
  100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(var(--el-color-primary-rgb), 0); }
}
</style>
