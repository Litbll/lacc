<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import { dronesApi } from '@/api/modules/drones'
import type { Drone } from '@/api/types'

const router = useRouter()
const loading = ref(false)
const rows = ref<Drone[]>([])

async function load() {
  loading.value = true
  try {
    rows.value = await dronesApi.list()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载无人机失败')
  } finally {
    loading.value = false
  }
}

function openDetail(row: Drone) {
  router.push({ name: 'droneDetail', params: { id: String(row.id) } })
}

onMounted(load)
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">无人机中心</div>
        <el-button @click="load">刷新</el-button>
      </div>
    </template>

    <el-table :data="rows" v-loading="loading" stripe height="calc(100vh - 220px)" @row-dblclick="openDetail">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="drone_code" label="编号" width="140" />
      <el-table-column prop="status" label="状态" width="140" />
      <el-table-column label="电量" width="160">
        <template #default="{ row }">
          <el-progress
            v-if="row.battery_pct !== null && row.battery_pct !== undefined"
            :percentage="row.battery_pct"
            :stroke-width="10"
            :status="row.battery_pct < 20 ? 'exception' : row.battery_pct < 50 ? 'warning' : 'success'"
          />
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="payload_capacity_kg" label="载重(kg)" width="120" />
      <el-table-column prop="last_seen_at" label="最后在线" min-width="180" />
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDetail(row)">详情</el-button>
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
</style>
