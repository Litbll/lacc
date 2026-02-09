<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi, type RoleCreate } from '@/api/modules/system'
import type { Role } from '@/api/types'

type PermissionItem = { id: number; code: string; name: string; description: string | null }

const loading = ref(false)
const roles = ref<Role[]>([])
const permissions = ref<PermissionItem[]>([])

const dialogOpen = ref(false)
const dialogTitle = ref('新建角色')
const editingRoleId = ref<number | null>(null)

const form = reactive<RoleCreate>({ code: '', name: '', description: '' })
const checkedPerms = ref<string[]>([])

const permsGrouped = computed(() => {
  const groups: Record<string, PermissionItem[]> = {}
  for (const p of permissions.value) {
    const prefix = p.code.split(':')[0] || '其它'
    groups[prefix] = groups[prefix] || []
    groups[prefix].push(p)
  }
  return Object.entries(groups).sort((a, b) => a[0].localeCompare(b[0]))
})

async function refresh() {
  loading.value = true
  try {
    const [ps, rs] = await Promise.all([systemApi.permissions(), systemApi.roles()])
    permissions.value = ps
    roles.value = rs
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.code = ''
  form.name = ''
  form.description = ''
  checkedPerms.value = []
  editingRoleId.value = null
  dialogTitle.value = '新建角色'
}

function openCreate() {
  resetForm()
  dialogOpen.value = true
}

function openEdit(r: Role) {
  resetForm()
  editingRoleId.value = r.id
  dialogTitle.value = '编辑角色'
  form.code = r.code
  form.name = r.name
  form.description = r.description || ''
  checkedPerms.value = [...(r.permission_codes || [])]
  dialogOpen.value = true
}

async function submit() {
  try {
    if (!form.name.trim()) return ElMessage.warning('请输入角色名称')
    if (!editingRoleId.value) {
      if (!form.code.trim()) return ElMessage.warning('请输入角色 code（英文/下划线）')
      const created = await systemApi.createRole(form)
      await systemApi.replaceRolePermissions(created.id, { permission_codes: checkedPerms.value })
      ElMessage.success('创建成功')
    } else {
      await systemApi.updateRole(editingRoleId.value, { name: form.name, description: form.description })
      await systemApi.replaceRolePermissions(editingRoleId.value, { permission_codes: checkedPerms.value })
      ElMessage.success('更新成功')
    }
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
        <el-button type="primary" :icon="Icons.Plus" @click="openCreate">新建角色</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="roles" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="角色" min-width="140" show-overflow-tooltip />
        <el-table-column prop="code" label="Code" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <el-tag size="small" class="code-tag">{{ row.code }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="说明" min-width="220" show-overflow-tooltip />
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
        <el-table-column label="操作" width="90" fixed="right" align="center">
          <template #default="{ row }">
            <el-button class="btn-edit" size="small" @click="openEdit(row)">
              编辑
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="720px" append-to-body align-center>
      <el-form label-width="90px">
        <el-form-item label="Code">
          <el-input v-model="form.code" :disabled="Boolean(editingRoleId)" placeholder="例如：market_staff" />
        </el-form-item>
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例如：市场部员工" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="form.description" placeholder="可选" />
        </el-form-item>
        <el-form-item label="权限">
          <div class="perm-box">
            <div v-for="[g, items] in permsGrouped" :key="g" class="perm-group">
              <div class="perm-group__title">{{ g }}</div>
              <el-checkbox-group v-model="checkedPerms">
                <el-checkbox v-for="p in items" :key="p.code" :label="p.code">
                  {{ p.name }}（{{ p.code }}）
                </el-checkbox>
              </el-checkbox-group>
            </div>
          </div>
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
  color: #1d4ed8;
}

.perm-box {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid rgba(15, 23, 42, 0.08);
  background: rgba(255, 255, 255, 0.6);
}
.perm-group__title {
  font-weight: 800;
  color: rgba(15, 23, 42, 0.85);
  margin-bottom: 6px;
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

:deep(.el-table th.el-table__cell) {
  background: #f8fafc;
  color: #334155;
  font-weight: 700;
}

:deep(.el-table__row:hover td) {
  background: rgba(15, 23, 42, 0.02);
}
</style>
