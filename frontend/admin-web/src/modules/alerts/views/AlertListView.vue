<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { alertsApi } from '@/api/modules/alerts'
import type { ColdChainAlert } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const loading = ref(false)
const rows = ref<ColdChainAlert[]>([])
const { can } = usePermissions()
const canRead = computed(() => can('alert:read'))

const filters = reactive({
  acknowledged: false,
})

async function load() {
  if (!canRead.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await alertsApi.list({ acknowledged: filters.acknowledged, limit: 200, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载告警失败')
  } finally {
    loading.value = false
  }
}

async function ack(row: ColdChainAlert) {
  if (!canRead.value) {
    ElMessage.warning('当前账号没有告警处理权限')
    return
  }
  try {
    await alertsApi.acknowledge(row.id)
    ElMessage.success('已确认')
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '确认失败')
  }
}

onMounted(load)
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">告警中心</div>
        <div class="filters">
          <el-switch v-model="filters.acknowledged" active-text="已确认" inactive-text="未确认" @change="load" />
          <el-button @click="load">刷新</el-button>
        </div>
      </div>
    </template>

    <el-table :data="rows" v-loading="loading" stripe height="calc(100vh - 220px)">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="order_id" label="订单" width="120" />
      <el-table-column prop="message" label="内容" min-width="260" />
      <el-table-column prop="temperature_c" label="温度(℃)" width="120" />
      <el-table-column prop="min_temp" label="下限" width="120" />
      <el-table-column prop="max_temp" label="上限" width="120" />
      <el-table-column label="状态" width="120">
        <template #default="{ row }">
          <el-tag :type="row.acknowledged ? 'success' : 'danger'" effect="light">
            {{ row.acknowledged ? '已确认' : '未确认' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="时间" min-width="180" />
      <el-table-column label="操作" width="120" fixed="right" align="center">
        <template #default="{ row }">
          <el-button size="small" type="primary" :disabled="row.acknowledged || !canRead" @click="ack(row)">确认</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<style scoped lang="scss">
.card {
  border-radius: 14px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.title {
  font-weight: 800;
}
.filters {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
