<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi, type DepartmentCreate } from '@/api/modules/system'
import type { Department } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const loading = ref(false)
const rows = ref<Department[]>([])
const { can } = usePermissions()
const canManage = computed(() => can('system:employee:manage'))

const dialogOpen = ref(false)
const form = reactive<DepartmentCreate>({ name: '', parent_id: null })

const parentOptions = computed(() => rows.value)

async function refresh() {
  if (!canManage.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await systemApi.departments()
  } finally {
    loading.value = false
  }
}

function openCreate() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有部门管理权限')
    return
  }
  form.name = ''
  form.parent_id = null
  dialogOpen.value = true
}

async function submit() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有部门管理权限')
    return
  }
  try {
    if (!form.name.trim()) return ElMessage.warning('请输入部门名称')
    await systemApi.createDepartment(form)
    ElMessage.success('创建成功')
    dialogOpen.value = false
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <div class="toolbar__left"></div>
      <div class="toolbar__right">
        <el-button :icon="Icons.Refresh" @click="refresh">刷新</el-button>
        <el-button type="primary" :icon="Icons.Plus" :disabled="!canManage" @click="openCreate">新建部门</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="rows" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="部门" min-width="160" />
        <el-table-column prop="parent_id" label="上级部门ID" width="120" />
      </el-table>
    </el-card>

    <el-dialog v-model="dialogOpen" title="新建部门" width="520px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="部门名称">
          <el-input v-model="form.name" placeholder="例如：市场部" />
        </el-form-item>
        <el-form-item label="上级部门">
          <el-select v-model="form.parent_id" clearable placeholder="可选" style="width: 100%">
            <el-option v-for="d in parentOptions" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogOpen = false">取消</el-button>
        <el-button type="primary" @click="submit">提交</el-button>
      </template>
    </el-dialog>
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
