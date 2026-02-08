<template>
  <div class="dashboard">
    <!-- KPI Header -->
    <div class="kpi-grid">
      <div v-for="k in kpis" :key="k.label" class="kpi-card" :style="{ '--color-glow': k.glowColor }">
        <div class="kpi-card__inner">
          <div class="kpi-card__info">
            <span class="kpi-card__label">{{ k.label }}</span>
            <h2 class="kpi-card__value">{{ k.value }}</h2>
            <div class="kpi-card__trend" :class="k.trendClass">
              <el-icon>
                <Icons.CaretTop v-if="k.trend > 0" />
                <Icons.CaretBottom v-else-if="k.trend < 0" />
                <Icons.Minus v-else />
              </el-icon>
              {{ Math.abs(k.trend) }}% {{ k.trendLabel }}
            </div>
          </div>
          <div class="kpi-card__icon-box" :style="{ background: k.iconBg, color: k.iconColor }">
            <el-icon :size="24"><component :is="k.icon" /></el-icon>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Content Grid -->
    <div class="main-grid">
      <!-- Chart Panel -->
      <el-card class="chart-panel premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.PieChart /></el-icon>
              <span>订单状态分布</span>
            </div>
            <el-button text :icon="Icons.Refresh" circle @click="refreshMetrics" />
          </div>
        </template>
        <div class="chart-container">
          <div ref="chartEl" class="main-chart" />
          <div class="chart-overlay">
            <div class="chart-overlay__val">{{ metrics?.orders_total || 0 }}</div>
            <div class="chart-overlay__label">订单总数</div>
          </div>
        </div>
      </el-card>

      <!-- Recent Activity Panel -->
      <el-card class="activity-panel premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.Memo /></el-icon>
              <span>实时系统日志</span>
            </div>
          <el-tag size="small" type="success" effect="dark" round>实时</el-tag>
          </div>
        </template>
        <div class="activity-list">
          <div v-if="recentActivities.length === 0" class="activity-empty">
            暂无动态，等待实时事件推送…
          </div>
          <div v-for="(item, i) in recentActivities" :key="i" class="activity-item">
            <div class="activity-item__dot" :class="item.type"></div>
            <div class="activity-item__content">
              <div class="activity-item__text">{{ item.text }}</div>
              <div class="activity-item__time">{{ item.time }}</div>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <div class="charts-grid">
      <el-card class="trend-panel premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.TrendCharts /></el-icon>
              <span>订单趋势（近 24 小时）</span>
            </div>
            <el-button text :icon="Icons.Refresh" circle @click="refreshMetrics" />
          </div>
        </template>
        <div class="chart-compact">
          <div ref="lineChartEl" class="mini-chart" />
        </div>
      </el-card>

      <el-card class="bar-panel premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.Histogram /></el-icon>
              <span>订单完成情况（近 7 天）</span>
            </div>
          </div>
        </template>
        <div class="chart-compact">
          <div ref="barChartEl" class="mini-chart" />
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent, TitleComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import * as Icons from '@element-plus/icons-vue'

import { dashboardApi } from '@/api/modules/dashboard'
import type { DashboardMetrics } from '@/api/types'
import { connectHub, type HubSocket } from '@/realtime/ws'

echarts.use([
  PieChart,
  LineChart,
  BarChart,
  TooltipComponent,
  LegendComponent,
  TitleComponent,
  GridComponent,
  CanvasRenderer,
])

const metrics = ref<DashboardMetrics | null>(null)
const chartEl = ref<HTMLDivElement | null>(null)
const chartInstance = ref<echarts.ECharts | null>(null)
const lineChartEl = ref<HTMLDivElement | null>(null)
const lineChartInstance = ref<echarts.ECharts | null>(null)
const barChartEl = ref<HTMLDivElement | null>(null)
const barChartInstance = ref<echarts.ECharts | null>(null)
const sockets = ref<HubSocket[]>([])
let resizeHandler: (() => void) | null = null
let disposed = false
let refreshTimer: number | null = null

function trendFor(key: keyof NonNullable<DashboardMetrics['trends']>) {
  const t = metrics.value?.trends?.[key]
  if (!t) return { pct: 0, direction: 'flat' as const, label: '较前一周期' }
  return t
}

const kpis = computed(() => [
  {
    label: '无人机集群',
    value: metrics.value?.drones_total ?? '0',
    icon: Icons.Guide,
    glowColor: 'rgba(59, 130, 246, 0.4)',
    iconBg: 'rgba(59, 130, 246, 0.1)',
    iconColor: '#3b82f6',
    trend: trendFor('drones_total').pct,
    trendClass: trendFor('drones_total').direction === 'flat' ? 'neutral' : trendFor('drones_total').direction,
    trendLabel: trendFor('drones_total').label,
  },
  {
    label: '活跃航线',
    value: metrics.value?.drones_in_flight ?? '0',
    icon: Icons.Van,
    glowColor: 'rgba(16, 185, 129, 0.4)',
    iconBg: 'rgba(16, 185, 129, 0.1)',
    iconColor: '#10b981',
    trend: trendFor('drones_in_flight').pct,
    trendClass: trendFor('drones_in_flight').direction === 'flat' ? 'neutral' : trendFor('drones_in_flight').direction,
    trendLabel: trendFor('drones_in_flight').label,
  },
  {
    label: '全站订单',
    value: metrics.value?.orders_total ?? '0',
    icon: Icons.Tickets,
    glowColor: 'rgba(99, 102, 241, 0.4)',
    iconBg: 'rgba(99, 102, 241, 0.1)',
    iconColor: '#6366f1',
    trend: trendFor('orders_total').pct,
    trendClass: trendFor('orders_total').direction === 'flat' ? 'neutral' : trendFor('orders_total').direction,
    trendLabel: trendFor('orders_total').label,
  },
  {
    label: '系统告警',
    value: metrics.value?.alerts_unacknowledged ?? '0',
    icon: Icons.Bell,
    glowColor: 'rgba(244, 63, 94, 0.4)',
    iconBg: 'rgba(244, 63, 94, 0.1)',
    iconColor: '#f43f5e',
    trend: trendFor('alerts_unacknowledged').pct,
    trendClass:
      trendFor('alerts_unacknowledged').direction === 'flat'
        ? 'neutral'
        : trendFor('alerts_unacknowledged').direction,
    trendLabel: trendFor('alerts_unacknowledged').label,
  },
])

const recentActivities = ref<Array<{ text: string; time: string; type: 'success' | 'info' | 'warning' | 'danger' }>>(
  [],
)

function pushActivity(
  item: { text: string; type: 'success' | 'info' | 'warning' | 'danger' },
  time = '刚刚',
) {
  recentActivities.value = [{ ...item, time }, ...recentActivities.value].slice(0, 12)
}

const chartData = computed(() => {
  const map = metrics.value?.orders_by_status ?? {}
  return Object.entries(map).map(([name, value]) => ({ 
    name, 
    value,
    itemStyle: {
      color: getStatusColor(name)
    }
  }))
})

function getStatusColor(status: string) {
  const colors: Record<string, string> = {
    'PENDING_PAYMENT': '#94a3b8',
    'PAID': '#3b82f6',
    'DISPATCHING': '#6366f1',
    'DELIVERING': '#10b981',
    'DELIVERED': '#059669',
    'CANCELLED': '#f43f5e'
  }
  return colors[status] || '#cbd5e1'
}

async function refreshMetrics() {
  if (disposed) return
  try {
    metrics.value = await dashboardApi.metrics()
    if (!disposed && chartInstance.value) {
      chartInstance.value.setOption({
        series: [{ data: chartData.value }],
      })
    }
    if (!disposed && lineChartInstance.value) {
      lineChartInstance.value.setOption({ xAxis: { data: orderHourlyLabels.value }, series: [{ data: orderHourlyCounts.value }] })
    }
    if (!disposed && barChartInstance.value) {
      barChartInstance.value.setOption({
        xAxis: { data: orderDailyLabels.value },
        series: [
          { data: orderDailyCreated.value },
          { data: orderDailyDelivered.value },
          { data: orderDailyCancelled.value },
        ],
      })
    }
  } catch (e) {
    if (!disposed) {
      ElMessage.error('加载仪表盘数据失败')
    }
  }
}

const orderHourly = computed(() => metrics.value?.series?.orders_hourly ?? [])
const orderHourlyLabels = computed(() => orderHourly.value.map((r) => r.ts))
const orderHourlyCounts = computed(() => orderHourly.value.map((r) => r.count))

const orderDaily = computed(() => metrics.value?.series?.orders_daily ?? [])
const orderDailyLabels = computed(() => orderDaily.value.map((r) => r.date))
const orderDailyCreated = computed(() => orderDaily.value.map((r) => r.created))
const orderDailyDelivered = computed(() => orderDaily.value.map((r) => r.delivered))
const orderDailyCancelled = computed(() => orderDaily.value.map((r) => r.cancelled))

function initChart() {
  if (disposed || !chartEl.value) return

  if (chartInstance.value) {
    try {
      chartInstance.value.dispose()
    } catch {}
    chartInstance.value = null
  }

  chartInstance.value = echarts.init(chartEl.value)
  chartInstance.value.setOption({
    tooltip: { 
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.9)',
      padding: [10, 15],
      textStyle: { color: '#1e293b' },
      extraCssText: 'box-shadow: 0 10px 30px rgba(0,0,0,0.1); border-radius: 8px; border: none;'
    },
    legend: { 
      orient: 'vertical',
      right: '5%',
      top: 'center',
      itemWidth: 12,
      itemHeight: 12,
      icon: 'circle'
    },
    series: [
      {
        type: 'pie',
        radius: ['62%', '85%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 4
        },
        label: { show: false },
        emphasis: {
          label: {
            show: false,
            fontSize: '20',
            fontWeight: 'bold'
          }
        },
        labelLine: { show: false },
        data: chartData.value
      }
    ]
  })
  resizeHandler = () => chartInstance.value?.resize()
  window.addEventListener('resize', resizeHandler)
}

function initLineChart() {
  if (disposed || !lineChartEl.value) return
  lineChartInstance.value?.dispose()
  lineChartInstance.value = echarts.init(lineChartEl.value)
  lineChartInstance.value.setOption({
    grid: { left: 40, right: 20, top: 20, bottom: 30 },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: orderHourlyLabels.value, axisLabel: { color: '#64748b', rotate: 0 } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(15,23,42,0.06)' } } },
    series: [
      {
        type: 'line',
        smooth: true,
        data: orderHourlyCounts.value,
        areaStyle: { color: 'rgba(99,102,241,0.12)' },
        lineStyle: { width: 3, color: '#6366f1' },
        itemStyle: { color: '#6366f1' },
        symbol: 'circle',
        symbolSize: 6,
      },
    ],
  })
}

function initBarChart() {
  if (disposed || !barChartEl.value) return
  barChartInstance.value?.dispose()
  barChartInstance.value = echarts.init(barChartEl.value)
  barChartInstance.value.setOption({
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    tooltip: { trigger: 'axis' },
    legend: { top: 0, left: 0, textStyle: { color: '#64748b' } },
    xAxis: { type: 'category', data: orderDailyLabels.value, axisLabel: { color: '#64748b' } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(15,23,42,0.06)' } } },
    series: [
      { name: '新增', type: 'bar', data: orderDailyCreated.value, itemStyle: { color: '#3b82f6' }, barMaxWidth: 22 },
      { name: '送达', type: 'bar', data: orderDailyDelivered.value, itemStyle: { color: '#10b981' }, barMaxWidth: 22 },
      { name: '取消', type: 'bar', data: orderDailyCancelled.value, itemStyle: { color: '#f43f5e' }, barMaxWidth: 22 },
    ],
  })
}

onMounted(async () => {
  try {
    await refreshMetrics()
    initChart()
    initLineChart()
    initBarChart()

    refreshTimer = window.setInterval(refreshMetrics, 10_000)
    sockets.value = [
      connectHub('/ws/orders', {
        onMessage: (msg) => {
          if (msg?.type === 'order_event' && msg?.summary) {
            pushActivity({ text: String(msg.summary), type: 'info' })
          }
          refreshMetrics()
        },
      }),
      connectHub('/ws/drones', {
        onMessage: (msg) => {
          if (msg?.type === 'telemetry') {
            pushActivity({ text: `无人机 #${msg.drone_id} 上报遥测`, type: 'success' })
          }
          refreshMetrics()
        },
      }),
    ]
  } catch (e: any) {
    ElMessage.error('仪表盘初始化失败')
  }
})

onBeforeUnmount(() => {
  disposed = true
  try {
    sockets.value.forEach((s) => s.close())
  } catch {}
  try {
    if (resizeHandler) window.removeEventListener('resize', resizeHandler)
  } catch {}
  try {
    chartInstance.value?.dispose()
  } catch {}
  try {
    lineChartInstance.value?.dispose()
    barChartInstance.value?.dispose()
  } catch {}
  if (refreshTimer) {
    window.clearInterval(refreshTimer)
    refreshTimer = null
  }
  chartInstance.value = null
  lineChartInstance.value = null
  barChartInstance.value = null
})
</script>

<style scoped lang="scss">
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 24px;
  animation: fadeIn 0.6s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}

/* KPI Cards */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.kpi-card {
  background: var(--app-card-bg);
  border-radius: 20px;
  padding: 24px;
  border: 1px solid var(--app-border);
  position: relative;
  overflow: hidden;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  cursor: default;

  &::after {
    content: '';
    position: absolute;
    bottom: -50px;
    right: -50px;
    width: 120px;
    height: 120px;
    background: var(--color-glow);
    filter: blur(60px);
    border-radius: 50%;
    opacity: 0.3;
    transition: opacity 0.3s ease;
  }

  &:hover {
    transform: translateY(-5px);
    box-shadow: var(--shadow-lg);
    border-color: hsla(var(--primary-h), var(--primary-s), var(--primary-l), 0.2);
    
    &::after { opacity: 0.6; }
  }

  &__inner {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    position: relative;
    z-index: 1;
  }

  &__label {
    font-size: 14px;
    color: var(--text-muted);
    font-weight: 600;
  }

  &__value {
    font-size: 32px;
    font-weight: 800;
    margin: 8px 0;
    color: var(--text-main);
  }

  &__trend {
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 12px;
    font-weight: 600;
    
    &.up { color: var(--success); }
    &.down { color: var(--danger); }
    &.neutral { color: var(--text-muted); }
  }

  &__icon-box {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    display: grid;
    place-items: center;
  }
}

/* Main Content Grid */
.main-grid {
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 24px;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-compact {
  height: 320px;
}

.mini-chart {
  width: 100%;
  height: 100%;
}

.premium-card {
  :deep(.el-card__header) {
    border-bottom: 1px solid rgba(15, 23, 42, 0.05);
    padding: 20px 24px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  
  &__title {
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 700;
    font-size: 16px;
    color: var(--text-main);
    
    .el-icon {
      color: var(--primary);
    }
  }
}

.chart-container {
  height: 400px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.main-chart {
  width: 100%;
  height: 100%;
}

.chart-overlay {
  position: absolute;
  left: 35%;
  top: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;
  
  &__val {
    font-size: 36px;
    font-weight: 800;
    color: var(--text-main);
    line-height: 1;
  }
  
  &__label {
    font-size: 12px;
    color: var(--text-muted);
    font-weight: 600;
    margin-top: 4px;
  }
}

/* Activity List */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 10px 0;
}

.activity-empty {
  color: var(--text-muted);
  font-size: 13px;
  padding: 6px 0;
}

.activity-item {
  display: flex;
  gap: 16px;
  position: relative;

  &::before {
    content: '';
    position: absolute;
    left: 4px;
    top: 20px;
    bottom: -20px;
    width: 2px;
    background: rgba(15, 23, 42, 0.03);
  }
  
  &:last-child::before { display: none; }

  &__dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #cbd5e1;
    margin-top: 6px;
    flex-shrink: 0;
    border: 2px solid #fff;
    box-shadow: 0 0 0 4px rgba(15, 23, 42, 0.02);
    z-index: 1;
    
    &.success { background: var(--success); }
    &.warning { background: var(--warning); }
    &.danger { background: var(--danger); }
    &.info { background: var(--primary); }
  }

  &__text {
    font-size: 14px;
    color: var(--text-main);
    font-weight: 500;
  }

  &__time {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 4px;
  }
}

@media (max-width: 1280px) {
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  .main-grid { grid-template-columns: 1fr; }
  .charts-grid { grid-template-columns: 1fr; }
}
</style>
