<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi } from '@/api/modules/system'
import type { ConsumerUser } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const loading = ref(false)
const rows = ref<ConsumerUser[]>([])
const filters = reactive({ search: '' })
const { can } = usePermissions()
const canManage = computed(() => can('system:consumer:manage'))

const filtered = computed(() => {
  const s = filters.search.trim()
  if (!s) return rows.value
  return rows.value.filter((r) => r.name.includes(s) || r.phone.includes(s) || (r.email || '').includes(s))
})

async function refresh() {
  if (!canManage.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await systemApi.consumers()
  } finally {
    loading.value = false
  }
}

async function toggleActive(row: ConsumerUser) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有消费者管理权限')
    return
  }
  try {
    await systemApi.updateConsumer(row.id, !row.is_active)
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

async function resetPassword(row: ConsumerUser) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有消费者管理权限')
    return
  }
  try {
    const res = await ElMessageBox.prompt('请输入新密码（至少 6 位）', '重置密码', {
      confirmButtonText: '提交',
      cancelButtonText: '取消',
      inputType: 'password',
      inputValidator: (v) => (String(v || '').length >= 6 ? true : '密码至少 6 位'),
    })
    const value = String((res as any).value || '')
    await systemApi.resetConsumerPassword(row.id, value)
    ElMessage.success('密码已重置')
  } catch {
    // ignored
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <div class="toolbar__left">
        <el-input v-model="filters.search" placeholder="搜索姓名/手机号/邮箱" clearable style="width: 260px" />
      </div>
      <div class="toolbar__right">
        <el-button :icon="Icons.Refresh" @click="refresh">刷新</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="filtered" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="姓名" min-width="140" show-overflow-tooltip />
        <el-table-column prop="phone" label="手机号" width="140" />
        <el-table-column prop="email" label="邮箱" min-width="180" show-overflow-tooltip />
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="row.is_active ? 'success' : 'info'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" :disabled="!canManage" @click="resetPassword(row)">重置密码</el-button>
            <el-button
              size="small"
              :type="row.is_active ? 'danger' : 'success'"
              :disabled="!canManage"
              @click="toggleActive(row)"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}
</style>
