<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import dayjs from 'dayjs'
import * as Icons from '@element-plus/icons-vue'

import { productCategoriesApi, type ProductCategoryCreate, type ProductCategoryUpdate } from '@/api/modules/productCategories'
import type { ProductCategory } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const loading = ref(false)
const rows = ref<ProductCategory[]>([])
const { can } = usePermissions()
const canManage = computed(() => can('product-category:manage'))

const filters = reactive({ search: '' })

const filtered = computed(() => {
  const keyword = filters.search.trim()
  if (!keyword) return rows.value
  return rows.value.filter((r) => r.name.includes(keyword) || r.code.includes(keyword))
})

async function refresh() {
  if (!canManage.value) {
    rows.value = []
    return
  }
  loading.value = true
  try {
    rows.value = await productCategoriesApi.list({ active_only: false })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载分类失败')
  } finally {
    loading.value = false
  }
}

const dialogOpen = ref(false)
const dialogTitle = ref('新建分类')
const editingId = ref<number | null>(null)

const form = reactive<ProductCategoryCreate>({
  code: '',
  name: '',
  description: '',
  is_active: true,
  sort_order: 0,
})

function resetForm() {
  form.code = ''
  form.name = ''
  form.description = ''
  form.is_active = true
  form.sort_order = 0
  editingId.value = null
  dialogTitle.value = '新建分类'
}

function openCreate() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有分类管理权限')
    return
  }
  resetForm()
  dialogOpen.value = true
}

function openEdit(row: ProductCategory) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有分类管理权限')
    return
  }
  editingId.value = row.id
  dialogTitle.value = `编辑：${row.name}`
  form.code = row.code
  form.name = row.name
  form.description = row.description || ''
  form.is_active = row.is_active
  form.sort_order = row.sort_order
  dialogOpen.value = true
}

async function submit() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有分类管理权限')
    return
  }
  if (!form.code.trim()) return ElMessage.warning('请输入分类编码')
  if (!form.name.trim()) return ElMessage.warning('请输入分类名称')
  try {
    if (editingId.value == null) {
      await productCategoriesApi.create(form)
      ElMessage.success('创建成功')
    } else {
      const payload: ProductCategoryUpdate = { ...form }
      await productCategoriesApi.update(editingId.value, payload)
      ElMessage.success('更新成功')
    }
    dialogOpen.value = false
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

async function removeRow(row: ProductCategory) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有分类管理权限')
    return
  }
  try {
    await ElMessageBox.confirm(`确认删除分类“${row.name}”？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
    await productCategoriesApi.remove(row.id)
    ElMessage.success('已删除')
    await refresh()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

async function toggleActive(row: ProductCategory) {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有分类管理权限')
    return
  }
  const next = !row.is_active
  try {
    await productCategoriesApi.update(row.id, { is_active: next })
    row.is_active = next
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '更新失败')
  }
}

onMounted(refresh)
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <div class="toolbar__left">
        <el-input v-model="filters.search" placeholder="搜索分类编码/名称" clearable style="width: 240px" />
      </div>
      <div class="toolbar__right">
        <el-button class="btn-refresh" :icon="Icons.Refresh" @click="refresh">刷新</el-button>
        <el-button class="btn-new" :icon="Icons.Plus" :disabled="!canManage" @click="openCreate">新建分类</el-button>
      </div>
    </div>

    <el-card shadow="never">
      <el-table :data="filtered" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="code" label="编码" width="140" show-overflow-tooltip />
        <el-table-column prop="name" label="名称" min-width="160" show-overflow-tooltip />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag size="small" :type="row.is_active ? 'success' : 'info'">
              {{ row.is_active ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="120" align="center" />
        <el-table-column prop="description" label="说明" min-width="200" show-overflow-tooltip />
        <el-table-column label="更新时间" width="180">
          <template #default="{ row }">
            {{ dayjs(row.updated_at).format('YYYY-MM-DD HH:mm:ss') }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button size="small" type="warning" :disabled="!canManage" @click="toggleActive(row)">
              {{ row.is_active ? '停用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" :disabled="!canManage" @click="removeRow(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="560px" append-to-body align-center @closed="resetForm">
      <el-form label-width="90px">
        <el-form-item label="分类编码">
          <el-input v-model="form.code" placeholder="例如：fruit" />
        </el-form-item>
        <el-form-item label="分类名称">
          <el-input v-model="form.name" placeholder="例如：水果" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="启用" inactive-text="停用" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="可选" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogOpen = false">取消</el-button>
        <el-button type="primary" :disabled="!canManage" @click="submit">提交</el-button>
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
