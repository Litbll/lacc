<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi, type EmployeeCreate, type EmployeeUpdate } from '@/api/modules/system'
import type { Department, Employee, Role } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const loading = ref(false)
const rows = ref<Employee[]>([])
const roles = ref<Role[]>([])
const departments = ref<Department[]>([])
const { can } = usePermissions()
const canManage = computed(() => can('system:employee:manage'))

const filters = reactive({ search: '' })

const filtered = computed(() => {
  const s = filters.search.trim()
  if (!s) return rows.value
  return rows.value.filter((r) => r.username.includes(s) || (r.display_name || '').includes(s))
})

async function refresh() {
  if (!canManage.value) {
    rows.value = []
    roles.value = []
    departments.value = []
    return
  }
  loading.value = true
  try {
    const [deps, rs, emps] = await Promise.all([systemApi.departments(), systemApi.roles(), systemApi.employees()])
    departments.value = deps
    roles.value = rs
    rows.value = emps
  } finally {
    loading.value = false
  }
}

const dialogOpen = ref(false)
const dialogTitle = ref('新建员工')
const editingId = ref<number | null>(null)

const form = reactive<EmployeeCreate & { role_ids: number[] }>({
  username: '',
  display_name: '',
  password: '',
  department_id: null,
  supervisor_id: null,
  role_ids: [],
  is_active: true,
})

function resetForm() {
  form.username = ''
  form.display_name = ''
  form.password = ''
  form.department_id = null
  form.supervisor_id = null
  form.role_ids = []
  form.is_active = true
  editingId.value = null
  dialogTitle.value = '新建员工'
}

function openCreate() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有员工管理权限')
    return
  }
  resetForm()
  dialogOpen.value = true
}

function openEdit(row: Employee) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有员工管理权限')
    return
  }
  resetForm()
  editingId.value = row.id
  dialogTitle.value = '编辑员工'
  form.username = row.username
  form.display_name = row.display_name
  form.department_id = row.department_id ?? row.department?.id ?? null
  form.supervisor_id = row.supervisor_id ?? null
  form.role_ids = (row.roles ?? []).map((r) => r.id)
  form.is_active = row.is_active
  dialogOpen.value = true
}

async function submit() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有员工管理权限')
    return
  }
  try {
    if (!form.display_name.trim()) return ElMessage.warning('请输入姓名')
    if (!editingId.value) {
      if (!form.username.trim()) return ElMessage.warning('请输入用户名')
      if (!form.password || form.password.length < 6) return ElMessage.warning('密码至少 6 位')
      await systemApi.createEmployee(form)
      ElMessage.success('创建成功')
    } else {
      const payload: EmployeeUpdate = {
        display_name: form.display_name,
        department_id: form.department_id,
        supervisor_id: form.supervisor_id,
        role_ids: form.role_ids,
        is_active: form.is_active,
      }
      await systemApi.updateEmployee(editingId.value, payload)
      ElMessage.success('更新成功')
    }
    dialogOpen.value = false
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

async function toggleActive(row: Employee) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有员工管理权限')
    return
  }
  try {
    await systemApi.updateEmployee(row.id, { is_active: !row.is_active })
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

async function resetPassword(row: Employee) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有员工管理权限')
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
    await systemApi.resetEmployeePassword(row.id, value)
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
        <el-input v-model="filters.search" placeholder="搜索用户名/姓名" clearable style="width: 240px" />
      </div>
      <div class="toolbar__right">
        <el-button :icon="Icons.Refresh" @click="refresh">刷新</el-button>
        <el-button type="primary" :icon="Icons.Plus" :disabled="!canManage" @click="openCreate">新建员工</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="filtered" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="username" label="用户名" min-width="140" show-overflow-tooltip />
        <el-table-column prop="display_name" label="姓名" min-width="140" show-overflow-tooltip />
        <el-table-column label="部门" width="140">
          <template #default="{ row }">
            <span>{{ row.department?.name || '—' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="角色" min-width="220">
          <template #default="{ row }">
            <el-tag v-for="r in row.roles || []" :key="r.code" size="small" style="margin-right: 6px">
              {{ r.name }}
            </el-tag>
            <span v-if="(row.roles || []).length === 0">—</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="row.is_active ? 'success' : 'info'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="300" fixed="right" align="center">
          <template #default="{ row }">
            <el-button class="btn-edit" size="small" :disabled="!canManage" @click="openEdit(row)">编辑</el-button>
            <el-button class="btn-reset" size="small" :disabled="!canManage" @click="resetPassword(row)">重置密码</el-button>
            <el-button 
              :class="row.is_active ? 'btn-danger' : 'btn-success'" 
              size="small" 
              :disabled="!canManage"
              @click="toggleActive(row)"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="560px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="用户名">
          <el-input v-model="form.username" :disabled="Boolean(editingId)" placeholder="登录用户名" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.display_name" placeholder="员工姓名" />
        </el-form-item>
        <el-form-item label="密码" v-if="!editingId">
          <el-input v-model="form.password" placeholder="至少 6 位" show-password />
        </el-form-item>
        <el-form-item label="部门">
          <el-select v-model="form.department_id" placeholder="选择部门" clearable style="width: 100%">
            <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role_ids" multiple filterable placeholder="选择角色" style="width: 100%">
            <el-option v-for="r in roles" :key="r.id" :label="r.name" :value="r.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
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

.btn-edit {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  border: none;
  color: #fff;
  border-radius: 20px;
  padding: 8px 18px;
  height: 32px;
  box-shadow: 0 4px 14px rgba(59, 130, 246, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;
  margin-right: 8px;
  
  &:hover {
    background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
    box-shadow: 0 6px 20px rgba(59, 130, 246, 0.6);
    transform: translateY(-2px);
  }
    
  &:active {
    transform: translateY(0);
    box-shadow: 0 2px 10px rgba(59, 130, 246, 0.4);
  }
}

.btn-reset {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  border: none;
  color: #fff;
  border-radius: 20px;
  padding: 8px 18px;
  height: 32px;
  box-shadow: 0 4px 14px rgba(245, 158, 11, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;
  margin-right: 8px;

  &:hover {
    background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
    box-shadow: 0 6px 20px rgba(245, 158, 11, 0.6);
    transform: translateY(-2px);
  }

  &:active {
    transform: translateY(0);
    box-shadow: 0 2px 10px rgba(245, 158, 11, 0.4);
  }
}

.btn-danger {
  background: linear-gradient(135deg, #ef4444 0%, #b91c1c 100%);
  border: none;
  color: #fff;
  border-radius: 20px;
  padding: 8px 18px;
  height: 32px;
  box-shadow: 0 4px 14px rgba(239, 68, 68, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;

  &:hover {
    background: linear-gradient(135deg, #f87171 0%, #ef4444 100%);
    box-shadow: 0 6px 20px rgba(239, 68, 68, 0.6);
    transform: translateY(-2px);
  }

  &:active {
    transform: translateY(0);
    box-shadow: 0 2px 10px rgba(239, 68, 68, 0.4);
  }
}

.btn-success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  border: none;
  color: #fff;
  border-radius: 20px;
  padding: 8px 18px;
  height: 32px;
  box-shadow: 0 4px 14px rgba(16, 185, 129, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-weight: 600;
  letter-spacing: 0.5px;

  &:hover {
    background: linear-gradient(135deg, #34d399 0%, #10b981 100%);
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.6);
    transform: translateY(-2px);
  }

  &:active {
    transform: translateY(0);
    box-shadow: 0 2px 10px rgba(16, 185, 129, 0.4);
  }
}
</style>
