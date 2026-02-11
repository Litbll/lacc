<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { dictsApi } from '@/api/modules/dicts'
import { systemApi, type RoleCreate } from '@/api/modules/system'
import type { DictOption, Role } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

type PermissionItem = { id: number; code: string; name: string; description: string | null }

const { can } = usePermissions()
const canRead = computed(() => can('system:rbac:read'))
const canWrite = computed(() => can('system:rbac:write'))

const loading = ref(false)
const roles = ref<Role[]>([])
const permissions = ref<PermissionItem[]>([])
const dataScopeOptions = ref<DictOption[]>([])

const dialogOpen = ref(false)
const dialogTitle = ref('新建角色')
const editingRoleId = ref<number | null>(null)

const form = reactive<RoleCreate>({ code: '', name: '', description: '', data_scope: 'all' })
const checkedPerms = ref<string[]>([])

const dataScopeMap = computed(() => {
  const map: Record<string, string> = {}
  for (const item of dataScopeOptions.value) {
    map[item.value] = item.label
  }
  return map
})

const permissionGroupLabels: Record<string, string> = {
  alert: '告警',
  dashboard: '仪表盘',
  delivery: '配送',
  'delivery-point': '配送点',
  drone: '无人机',
  finance: '财务',
  inventory: '库存',
  market: '市场',
  marketing: '营销',
  membership: '会员',
  order: '订单',
  procurement: '采购',
  product: '商品',
  'product-category': '分类',
  system: '系统',
  warehouse: '仓储',
}

function groupLabel(key: string) {
  return permissionGroupLabels[key] || '其他'
}

const permsGrouped = computed(() => {
  const groups: Record<string, PermissionItem[]> = {}
  for (const p of permissions.value) {
    const prefix = p.code.split(':')[0] || '其他'
    groups[prefix] = groups[prefix] || []
    groups[prefix].push(p)
  }
  return Object.entries(groups).sort((a, b) => a[0].localeCompare(b[0]))
})

async function refresh() {
  if (!canRead.value) {
    roles.value = []
    permissions.value = []
    dataScopeOptions.value = []
    return
  }
  loading.value = true
  try {
    const [dicts, ps, rs] = await Promise.all([dictsApi.admin(), systemApi.permissions(), systemApi.roles()])
    permissions.value = ps
    roles.value = rs
    dataScopeOptions.value = dicts.role_data_scope || []
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.code = ''
  form.name = ''
  form.description = ''
  form.data_scope = 'all'
  checkedPerms.value = []
  editingRoleId.value = null
  dialogTitle.value = '新建角色'
}

function openCreate() {
  if (!canWrite.value) {
    ElMessage.warning('当前账号没有角色管理权限')
    return
  }
  resetForm()
  dialogOpen.value = true
}

function openEdit(r: Role) {
  if (!canWrite.value) {
    ElMessage.warning('当前账号没有角色管理权限')
    return
  }
  resetForm()
  editingRoleId.value = r.id
  dialogTitle.value = '编辑角色'
  form.code = r.code
  form.name = r.name
  form.description = r.description || ''
  form.data_scope = r.data_scope || 'all'
  checkedPerms.value = [...(r.permission_codes || [])]
  dialogOpen.value = true
}

async function submit() {
  try {
    if (!form.name.trim()) return ElMessage.warning('请输入角色名称')
    if (!editingRoleId.value) {
      if (!form.code.trim()) return ElMessage.warning('请输入角色编码（英文/下划线）')
      const created = await systemApi.createRole(form)
      await systemApi.replaceRolePermissions(created.id, { permission_codes: checkedPerms.value })
      ElMessage.success('创建成功')
    } else {
      await systemApi.updateRole(editingRoleId.value, {
        name: form.name,
        description: form.description,
        data_scope: form.data_scope,
      })
      await systemApi.replaceRolePermissions(editingRoleId.value, { permission_codes: checkedPerms.value })
      ElMessage.success('更新成功')
    }
    dialogOpen.value = false
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

async function removeRole(r: Role) {
  if (r.is_system) {
    ElMessage.warning('系统角色不可删除')
    return
  }
  if (!canWrite.value) {
    ElMessage.warning('当前账号没有角色管理权限')
    return
  }
  try {
    await ElMessageBox.confirm(`确认删除角色“${r.name}”？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
    await systemApi.deleteRole(r.id)
    ElMessage.success('已删除')
    await refresh()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <div class="toolbar__left"></div>
      <div class="toolbar__right">
        <el-button class="btn-refresh" :icon="Icons.Refresh" @click="refresh">刷新</el-button>
        <el-button v-if="canWrite" class="btn-new" :icon="Icons.Plus" @click="openCreate">新建角色</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="roles" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="角色" min-width="140" show-overflow-tooltip />
        <el-table-column prop="code" label="编码" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <el-tag size="small" class="code-tag">{{ row.code }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="data_scope" label="数据范围" width="140">
          <template #default="{ row }">
            {{ dataScopeMap[row.data_scope] || row.data_scope || '—' }}
          </template>
        </el-table-column>
        <el-table-column prop="description" label="说明" min-width="200" show-overflow-tooltip />
        <el-table-column label="权限" min-width="320">
          <template #default="{ row }">
            <el-tag
              v-for="c in row.permission_codes || []"
              :key="c"
              size="small"
              class="perm-tag"
              effect="light"
            >
              {{ c }}
            </el-tag>
            <el-tag v-if="(row.permission_codes || []).length === 0" size="small" type="info" effect="light">暂无</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right" align="center">
          <template #default="{ row }">
            <el-button class="btn-edit" size="small" :disabled="!canWrite" @click="openEdit(row)">编辑</el-button>
            <el-button
              class="btn-delete"
              size="small"
              :disabled="row.is_system || !canWrite"
              @click="removeRole(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="760px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="编码">
          <el-input v-model="form.code" :disabled="Boolean(editingRoleId)" placeholder="例如：market_staff" />
        </el-form-item>
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例如：市场部员工" />
        </el-form-item>
        <el-form-item label="数据范围">
          <el-select v-model="form.data_scope" placeholder="选择范围" style="width: 100%">
            <el-option v-for="o in dataScopeOptions" :key="o.value" :label="o.label" :value="o.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="form.description" placeholder="可选" />
        </el-form-item>
        <el-form-item label="权限">
          <div class="perm-box">
            <div v-for="[g, items] in permsGrouped" :key="g" class="perm-group">
              <div class="perm-group__title">{{ groupLabel(g) }}</div>
              <el-checkbox-group v-model="checkedPerms">
                <el-checkbox v-for="p in items" :key="p.code" :label="p.code">
                  {{ p.name }}
                </el-checkbox>
              </el-checkbox-group>
            </div>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogOpen = false">取消</el-button>
        <el-button type="primary" :disabled="!canWrite" @click="submit">提交</el-button>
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

.code-tag {
  background: rgba(15, 23, 42, 0.06);
  border-color: transparent;
  color: #0f172a;
}

.perm-tag {
  margin-right: 6px;
  margin-bottom: 6px;
  border-color: transparent;
  background: rgba(59, 130, 246, 0.12);
}

.perm-box {
  max-height: 360px;
  overflow: auto;
  border: 1px solid #edf0f5;
  border-radius: 10px;
  padding: 12px;
}

.perm-group {
  &__title {
    font-weight: 600;
    margin-bottom: 6px;
  }
  & + & {
    margin-top: 12px;
  }
}
</style>

