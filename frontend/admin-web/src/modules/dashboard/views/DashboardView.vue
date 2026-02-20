<template>
  <div class="dashboard">
    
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

    
    <div class="triple-grid">
      <el-card class="chart-panel premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.PieChart /></el-icon>
              <span>订单状态分配</span>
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

      <el-card class="premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.Goods /></el-icon>
              <span>热销商品 TOP 3</span>
            </div>
          </div>
        </template>
        <el-table :data="topProducts" size="small" height="150" stripe>
          <el-table-column prop="name" label="商品" min-width="160" show-overflow-tooltip />
          <el-table-column prop="sales" label="销量" width="90" align="right" />
          <el-table-column label="评分" width="140">
            <template #default="{ row }">
              <el-rate :model-value="Number(row.rating || 0)" disabled allow-half />
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>

    <div class="secondary-grid">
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
            暂无动态，等待实时活动推送……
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

    <div class="support-grid">
      <el-card class="premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.MagicStick /></el-icon>
              <span>冷链温湿度（近 60 分钟）</span>
            </div>
          </div>
        </template>
        <div class="chart-compact">
          <div ref="telemetryChartEl" class="mini-chart" />
        </div>
      </el-card>

      <el-card class="premium-card">
        <template #header>
          <div class="card-header">
            <div class="card-header__title">
              <el-icon><Icons.Location /></el-icon>
              <span>订单热力（近 2 小时）</span>
            </div>
          </div>
        </template>
        <div class="heatmap-box">
          <AMapContainer :zoom="11" view-mode="2D" @map-ready="onHeatMapReady" />
          <div v-if="orderHeatPoints.length === 0" class="heatmap-empty">暂无订单坐标数据</div>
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
import AMapContainer from '@/components/AMapContainer.vue'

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
const telemetryChartEl = ref<HTMLDivElement | null>(null)
const telemetryChartInstance = ref<echarts.ECharts | null>(null)
const sockets = ref<HubSocket[]>([])
let resizeHandler: (() => void) | null = null
let disposed = false
let refreshTimer: number | null = null
let heatMapLayer: any = null
let heatMapReady = false

function trendFor(key: keyof NonNullable<DashboardMetrics['trends']>) {
  const t = metrics.value?.trends?.[key]
  if (!t) return { pct: 0, direction: 'flat' as const, label: '较前一周期' }
  return t
}

const currencyFormatter = new Intl.NumberFormat('zh-CN', {
  style: 'currency',
  currency: 'CNY',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

function numberOrZero(value?: number | null) {
  return Number.isFinite(value as number) ? Number(value) : 0
}

function formatCurrency(value?: number | null) {
  return currencyFormatter.format(numberOrZero(value))
}

function formatPercent(value?: number | null) {
  return `${numberOrZero(value).toFixed(1)}%`
}

const kpis = computed(() => [
  {
    label: '销售额',
    value: formatCurrency(metrics.value?.sales_total),
    icon: Icons.Coin,
    glowColor: 'rgba(59, 130, 246, 0.4)',
    iconBg: 'rgba(59, 130, 246, 0.1)',
    iconColor: '#3b82f6',
    trend: trendFor('sales_total').pct,
    trendClass: trendFor('sales_total').direction === 'flat' ? 'neutral' : trendFor('sales_total').direction,
    trendLabel: trendFor('sales_total').label,
  },
  {
    label: '在飞无人机',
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
    label: '按时率',
    value: formatPercent(metrics.value?.on_time_rate),
    icon: Icons.Clock,
    glowColor: 'rgba(244, 63, 94, 0.4)',
    iconBg: 'rgba(244, 63, 94, 0.1)',
    iconColor: '#f43f5e',
    trend: trendFor('on_time_rate').pct,
    trendClass:
      trendFor('on_time_rate').direction === 'flat'
        ? 'neutral'
        : trendFor('on_time_rate').direction,
    trendLabel: trendFor('on_time_rate').label,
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

const statusMap: Record<string, { label: string; color: string }> = {
  pending: { label: '待处理', color: '#f59e0b' },
  pending_payment: { label: '待支付', color: '#94a3b8' },
  paid: { label: '已支付', color: '#3b82f6' },
  dispatching: { label: '分拣中', color: '#6366f1' },
  delivering: { label: '配送中', color: '#10b981' },
  delivered: { label: '已送达', color: '#059669' },
  cancelled: { label: '已取消', color: '#f43f5e' },
}

const chartData = computed(() => {
  const map = metrics.value?.orders_by_status ?? {}
  return Object.entries(map).map(([name, value]) => {
    const key = name.toLowerCase()
    const info = statusMap[key] || { label: name, color: '#cbd5e1' }
    return {
      name: info.label,
      value: numberOrZero(value as number),
      itemStyle: {
        color: info.color,
      },
    }
  })
})

function getStatusColor(status: string) {
  const key = status.toLowerCase()
  return statusMap[key]?.color || '#cbd5e1'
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
    if (!disposed && telemetryChartInstance.value) {
      telemetryChartInstance.value.setOption({
        xAxis: { data: coldChainLabels.value },
        series: [{ data: coldChainTemp.value }, { data: coldChainHumidity.value }],
      })
    }
    if (!disposed && heatMapReady) {
      updateHeatMap()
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

const coldChainSeries = computed(() => metrics.value?.series?.cold_chain_telemetry ?? [])
const coldChainLabels = computed(() => coldChainSeries.value.map((r) => r.ts))
const coldChainTemp = computed(() => coldChainSeries.value.map((r) => r.avg_temp))
const coldChainHumidity = computed(() => coldChainSeries.value.map((r) => r.avg_humidity))

const topProducts = computed(() => metrics.value?.top?.products ?? [])
const orderHeatPoints = computed(() => metrics.value?.top?.order_heat_points ?? [])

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
      orient: 'horizontal',
      left: 'center',
      bottom: 6,
      itemWidth: 10,
      itemHeight: 10,
      icon: 'circle'
    },
    series: [
      {
        type: 'pie',
        radius: ['62%', '85%'],
        center: ['50%', '50%'],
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

function initTelemetryChart() {
  if (disposed || !telemetryChartEl.value) return
  telemetryChartInstance.value?.dispose()
  telemetryChartInstance.value = echarts.init(telemetryChartEl.value)
  telemetryChartInstance.value.setOption({
    grid: { left: 40, right: 20, top: 30, bottom: 30 },
    tooltip: { trigger: 'axis' },
    legend: { top: 0, left: 0, textStyle: { color: '#64748b' } },
    xAxis: { type: 'category', data: coldChainLabels.value, axisLabel: { color: '#64748b' } },
    yAxis: { type: 'value', axisLabel: { color: '#64748b' }, splitLine: { lineStyle: { color: 'rgba(15,23,42,0.06)' } } },
    series: [
      {
        name: '温度(℃)',
        type: 'line',
        smooth: true,
        data: coldChainTemp.value,
        lineStyle: { width: 2, color: '#3b82f6' },
        itemStyle: { color: '#3b82f6' },
        symbolSize: 5,
      },
      {
        name: '湿度(%)',
        type: 'line',
        smooth: true,
        data: coldChainHumidity.value,
        lineStyle: { width: 2, color: '#10b981' },
        itemStyle: { color: '#10b981' },
        symbolSize: 5,
      },
    ],
  })
}

function onHeatMapReady({ AMap, map }: { AMap: any; map: any }) {
  try {
    heatMapLayer = new AMap.HeatMap(map, {
      radius: 25,
      opacity: [0, 0.8],
      gradient: { 0.3: 'rgb(0, 255, 255)', 0.5: 'rgb(0, 110, 255)', 0.7: 'rgb(100, 0, 255)', 1.0: 'rgb(255, 0, 0)' },
    })
    heatMapReady = true
    updateHeatMap()
  } catch (e) {
    console.error('heatmap init failed', e)
  }
}

function updateHeatMap() {
  if (!heatMapLayer) return
  const data = orderHeatPoints.value.map((p) => ({ lng: p.lng, lat: p.lat, count: 1 }))
  heatMapLayer.setDataSet({ data, max: 5 })
}

onMounted(async () => {
  try {
    await refreshMetrics()
    initChart()
    initLineChart()
    initBarChart()
    initTelemetryChart()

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
            pushActivity({ text: `无人机#${msg.drone_id} 上报遥测`, type: 'success' })
          }
          refreshMetrics()
        },
      }),
    ]

    resizeHandler = () => {
      chartInstance.value?.resize()
      lineChartInstance.value?.resize()
      barChartInstance.value?.resize()
      telemetryChartInstance.value?.resize()
    }
    window.addEventListener('resize', resizeHandler)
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
    telemetryChartInstance.value?.dispose()
  } catch {}
  if (refreshTimer) {
    window.clearInterval(refreshTimer)
    refreshTimer = null
  }
  chartInstance.value = null
  lineChartInstance.value = null
  barChartInstance.value = null
  telemetryChartInstance.value = null
})
</script>

<style scoped lang="scss">
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
  animation: fadeIn 0.6s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}


.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.kpi-card {
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 20px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  position: relative;
  overflow: hidden;
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
  cursor: default;

  &::after {
    content: '';
    position: absolute;
    bottom: -40px;
    right: -40px;
    width: 140px;
    height: 140px;
    background: var(--color-glow);
    filter: blur(50px);
    border-radius: 50%;
    opacity: 0.2;
    transition: all 0.5s ease;
  }

  &:hover {
    transform: translateY(-6px) scale(1.02);
    box-shadow: 0 20px 40px -12px rgba(0, 0, 0, 0.1);
    background: rgba(255, 255, 255, 0.9);
    border-color: rgba(255, 255, 255, 0.8);

    &::after { 
      opacity: 0.5;
      transform: scale(1.2);
    }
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
    font-size: 26px;
    font-weight: 800;
    margin: 6px 0;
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
    width: 44px;
    height: 44px;
    border-radius: 14px;
    display: grid;
    place-items: center;
  }
}


.triple-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.secondary-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.support-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.chart-compact {
  height: 180px;
}

.mini-chart {
  width: 100%;
  height: 100%;
}

.premium-card {
  :deep(.el-card__header) {
    border-bottom: 1px solid rgba(15, 23, 42, 0.05);
    padding: 14px 16px;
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
  height: 200px;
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
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  pointer-events: none;

  &__val {
    font-size: 20px;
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


.activity-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 4px 0;
}

.activity-empty {
  color: var(--text-muted);
  font-size: 13px;
  padding: 6px 0;
}

.activity-item {
  display: flex;
  gap: 12px;
  position: relative;

  &::before {
    content: '';
    position: absolute;
    left: 4px;
    top: 20px;
    bottom: -12px;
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
    font-size: 13px;
    color: var(--text-main);
    font-weight: 500;
  }

  &__time {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 4px;
  }
}

.heatmap-box {
  position: relative;
  height: 180px;
  border-radius: 14px;
  overflow: hidden;
  background: #0b1220;
}

.heatmap-empty {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  color: rgba(148, 163, 184, 0.95);
  font-size: 13px;
  pointer-events: none;
  background: linear-gradient(180deg, rgba(11, 18, 32, 0.05), rgba(11, 18, 32, 0.2));
}

@media (max-width: 1440px) {
  .kpi-grid { grid-template-columns: repeat(2, 1fr); }
  .triple-grid { grid-template-columns: 1fr; }
  .secondary-grid { grid-template-columns: 1fr; }
  .support-grid { grid-template-columns: 1fr; }
}

@media (max-width: 1024px) {
  .triple-grid { grid-template-columns: 1fr; }
}
</style>
