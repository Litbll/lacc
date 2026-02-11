<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import * as Icons from '@element-plus/icons-vue'

import { dictsApi } from '@/api/modules/dicts'
import { ordersApi } from '@/api/modules/orders'
import type { DictOption, Order } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const router = useRouter()
const loading = ref(false)
const rows = ref<Order[]>([])
const { can } = usePermissions()
const canRead = computed(() => can('order:read'))

const filters = reactive({
  status: '',
})

const statusOptions = ref<DictOption[]>([])
const statusMap = computed(() => {
  const map: Record<string, DictOption> = {}
  for (const item of statusOptions.value) {
    if (item.value) map[item.value] = item
  }
  return map
})
function statusMeta(status: string): { text: string; type: 'success' | 'warning' | 'info' | 'danger' } {
  const meta = statusMap.value[status]
  if (meta) {
    return { text: meta.label, type: (meta.tag as any) || 'info' }
  }
  return { text: status, type: 'info' }
}

function money(value: number) {
  return `￥${value.toFixed(2)}`
}

async function loadDicts() {
  if (!canRead.value) return
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.order_status_filters || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}

async function load() {
  if (!canRead.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await ordersApi.list({
      status: filters.status || undefined,
      limit: 200,
      offset: 0,
    })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载订单失败')
  } finally {
    loading.value = false
  }
}

function openDetail(row: Order) {
  router.push({ name: 'orderDetail', params: { id: String(row.id) } })
}

onMounted(() => {
  loadDicts()
  load()
})
</script>

<template>
  <div class="page-container">
    <el-card class="premium-card">
      <template #header>
        <div class="card-header">
          <div class="card-header__title">
            <el-icon><Icons.List /></el-icon>
            <span>订单中心</span>
          </div>
          <div class="header-actions">
            <el-select v-model="filters.status" placeholder="订单状态" @change="load" class="status-select">
              <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value" />
            </el-select>
            <el-button class="btn-refresh" :icon="Icons.Refresh" @click="load" circle />
          </div>
        </div>
      </template>

      <el-table 
        :data="rows" 
        v-loading="loading" 
        height="calc(100vh - 240px)" 
        class="custom-table"
        @row-dblclick="openDetail"
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="order_no" label="订单流水号" min-width="200">
          <template #default="{ row }">
            <span class="order-no">{{ row.order_no }}</span>
          </template>
        </el-table-column>
        <el-table-column label="交易状态" width="140">
          <template #default="{ row }">
            <div class="status-tag" :class="statusMeta(row.status).type">
              {{ statusMeta(row.status).text }}
            </div>
          </template>
        </el-table-column>
        <el-table-column label="支付金额" width="120">
          <template #default="{ row }">
            <span class="price-val">{{ money(row.total_price) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="cold_chain_type" label="冷链类型" width="130">
          <template #default="{ row }">
            <el-tag size="small" effect="plain">{{ row.cold_chain_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="drone_id" label="指派无人机" width="120" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.drone_id" type="info" size="small">{{ row.drone_id }}</el-tag>
            <span v-else class="text-placeholder">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="ship_name" label="收货人" width="140" />
        <el-table-column prop="ship_phone" label="联系电话" width="140" />
        <el-table-column label="下单时间" min-width="180">
          <template #default="{ row }">
            <div class="time-cell">
              <el-icon><Icons.Clock /></el-icon>
              <span>{{ dayjs(row.created_at).format('YYYY-MM-DD HH:mm:ss') }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right" align="center">
          <template #default="{ row }">
            <el-button class="btn-edit" size="small" :icon="Icons.ArrowRight" @click="openDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.page-container {
  animation: fadeIn 0.5s ease-out;
}

.status-select {
  width: 150px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-header__title {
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

.order-no {
  font-family: monospace;
  font-weight: 600;
  color: var(--primary);
}

.price-val {
  font-weight: 700;
  color: var(--text-main);
}

.time-cell {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--text-muted);
  font-size: 13px;
}

.status-tag {
  display: inline-flex;
  padding: 4px 12px;
  border-radius: 99px;
  font-size: 12px;
  font-weight: 700;
  
  &.info { background: #f1f5f9; color: #64748b; }
  &.success { background: #f0fdf4; color: #10b981; }
  &.warning { background: #fffbeb; color: #f59e0b; }
  &.danger { background: #fef2f2; color: #f43f5e; }
}

.text-placeholder {
  color: #cbd5e1;
}

:deep(.custom-table) {
  --el-table-row-hover-bg-color: rgba(99, 102, 241, 0.04);
  
  .el-table__header-wrapper th {
    font-size: 13px;
    letter-spacing: 0.5px;
  }
}
</style>


