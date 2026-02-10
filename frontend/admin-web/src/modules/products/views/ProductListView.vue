<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { dictsApi } from '@/api/modules/dicts'
import { productCategoriesApi } from '@/api/modules/productCategories'
import { filesApi } from '@/api/modules/files'
import { productsApi, type ProductCreate, type ProductUpdate } from '@/api/modules/products'
import type { DictOption, Product, ProductCategory } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
import { parseCsv, toCsv } from '@/utils/csv'
import { downloadText } from '@/utils/download'

const loading = ref(false)
const rows = ref<Product[]>([])

const filters = reactive({
  search: '',
  category: '',
  sort: '',
})

const categories = ref<ProductCategory[]>([])
const categoryFilterOptions = computed(() => [
  { label: '全部', value: '' },
  ...categories.value.filter((c) => c.is_active).map((c) => ({ label: c.name, value: c.code })),
])
const categoryOptions = computed(() => categories.value.filter((c) => c.is_active))

const coldChainOptions = ref<DictOption[]>([])
const sortOptions = ref<DictOption[]>([])

const filtered = computed(() => rows.value)
const categoryLabelMap = computed(() => Object.fromEntries(categories.value.map((c) => [c.code, c.name])))
const coldChainLabelMap = computed(() =>
  Object.fromEntries(coldChainOptions.value.map((c) => [c.value, c.label])),
)

const dialogOpen = ref(false)
const dialogTitle = ref('新建商品')
const editingId = ref<number | null>(null)

const form = reactive<ProductCreate>({
  name: '',
  category: '',
  price: 0,
  stock: 0,
  cold_chain_type: 'normal',
  description: '',
  image_url: null,
})

const editingProduct = computed(() =>
  editingId.value == null ? null : rows.value.find((r) => r.id === editingId.value) || null,
)
const currentSales = computed(() => editingProduct.value?.sales ?? 0)
const currentRating = computed(() => editingProduct.value?.rating ?? 0)

const imageInputRef = ref<HTMLInputElement | null>(null)
const uploadingImage = ref(false)

const { can } = usePermissions()
const canCreate = computed(() => can('product:create'))
const canUpdate = computed(() => can('product:update'))
const canDelete = computed(() => can('product:delete'))
const canImport = computed(() => can('product:import'))

function resetForm() {
  form.name = ''
  form.category = ''
  form.price = 0
  form.stock = 0
  form.cold_chain_type = 'normal'
  form.description = ''
  form.image_url = null
  editingId.value = null
  dialogTitle.value = '新建商品'
}

function openCreate() {
  if (!canCreate.value) {
    ElMessage.warning('当前账号没有新建权限')
    return
  }
  resetForm()
  dialogOpen.value = true
}

function openEdit(p: Product) {
  if (!canUpdate.value) {
    ElMessage.warning('当前账号没有编辑权限')
    return
  }
  editingId.value = p.id
  dialogTitle.value = `编辑：${p.name}`
  form.name = p.name
  form.category = p.category
  form.price = Number(p.price)
  form.stock = Number(p.stock)
  form.cold_chain_type = p.cold_chain_type
  form.description = p.description || ''
  form.image_url = p.image_url ?? null
  dialogOpen.value = true
}

function triggerImagePick() {
  imageInputRef.value?.click()
}

async function onPickImageFile(evt: Event) {
  const input = evt.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return
  if (!file.type.startsWith('image/')) {
    ElMessage.warning('请选择图片文件')
    input.value = ''
    return
  }
  if (file.size > 2 * 1024 * 1024) {
    ElMessage.warning('图片大小请控制在 2MB 以内')
    input.value = ''
    return
  }
  uploadingImage.value = true
  try {
    const res = await filesApi.uploadPublicImage(file)
    form.image_url = res.url
    ElMessage.success('图片已上传')
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '上传失败')
  } finally {
    uploadingImage.value = false
  }
  input.value = ''
}

async function submit() {
  if (editingId.value == null && !canCreate.value) {
    ElMessage.warning('当前账号没有新建权限')
    return
  }
  if (editingId.value != null && !canUpdate.value) {
    ElMessage.warning('当前账号没有编辑权限')
    return
  }
  if (!form.name.trim()) {
    ElMessage.warning('请填写商品名称')
    return
  }
  if (!form.category.trim()) {
    ElMessage.warning('请选择商品分类')
    return
  }
  try {
    if (editingId.value == null) {
      await productsApi.create(form)
      ElMessage.success('已创建')
    } else {
      const payload: ProductUpdate = { ...form }
      await productsApi.update(editingId.value, payload)
      ElMessage.success('已更新')
    }
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}

async function removeRow(p: Product) {
  if (!canDelete.value) {
    ElMessage.warning('当前账号没有删除权限')
    return
  }
  try {
    await ElMessageBox.confirm(`确认删除商品“${p.name}”？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
    await productsApi.remove(p.id)
    ElMessage.success('已删除')
    await load()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '删除失败')
  }
}

const importOpen = ref(false)
const importFileName = ref('')
const importItems = ref<ProductCreate[]>([])
const importErrors = ref<string[]>([])

function openImport() {
  if (!canImport.value) {
    ElMessage.warning('当前账号没有导入权限')
    return
  }
  importOpen.value = true
  importFileName.value = ''
  importItems.value = []
  importErrors.value = []
}

function downloadTemplate() {
  const sampleCategory = categories.value.find((c) => c.is_active)?.code || 'fruit'
  const headers = ['name', 'category', 'price', 'stock', 'cold_chain_type', 'description', 'image_url']
  const example = [
    {
      name: '示例商品',
      category: sampleCategory,
      price: 12.5,
      stock: 100,
      cold_chain_type: 'cold',
      description: '可选，支持逗号/换行请用双引号包裹',
      image_url: '',
    },
  ]
  downloadText('products.template.csv', toCsv(headers, example), 'text/csv;charset=utf-8')
}

async function onPickImportFile(evt: Event) {
  const input = evt.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file) return

  importFileName.value = file.name
  importItems.value = []
  importErrors.value = []

  const text = await file.text()
  const { headers, rows: records } = parseCsv(text)

  if (headers.length === 0) {
    importErrors.value = ['CSV 为空或无表头']
    return
  }

  const normalizedHeaders = new Set(headers.map((h) => h.trim()))
  for (const required of ['name', 'category', 'price', 'stock', 'cold_chain_type']) {
    if (!normalizedHeaders.has(required)) {
      importErrors.value = [`缺少必填列：${required}`]
      return
    }
  }

  const errors: string[] = []
  const items: ProductCreate[] = []

  for (const [i, record] of records.entries()) {
    const r = record ?? {}
    const rowNo = i + 2
    const name = (r.name || '').trim()
    const category = (r.category || '').trim()
    const price = Number((r.price || '').trim())
    const stock = Number((r.stock || '').trim())
    const coldChainType = (r.cold_chain_type || '').trim() || 'normal'

    if (!name) errors.push(`第 ${rowNo} 行：name 不能为空`)
    if (!category) errors.push(`第 ${rowNo} 行：category 不能为空`)
    if (Number.isNaN(price) || price < 0) errors.push(`第 ${rowNo} 行：price 不是有效数字`)
    if (!Number.isFinite(stock) || Number.isNaN(stock) || stock < 0) {
      errors.push(`第 ${rowNo} 行：stock 不是有效数字`)
    }

    items.push({
      name,
      category,
      price: Number.isNaN(price) ? 0 : price,
      stock: Number.isNaN(stock) ? 0 : Math.trunc(stock),
      cold_chain_type: coldChainType,
      description: (r.description || '').trim(),
      image_url: (r.image_url || '').trim() || null,
    })
  }

  importErrors.value = errors
  importItems.value = errors.length ? [] : items
}

async function confirmImport() {
  if (!importItems.value.length) {
    ElMessage.warning('请先选择并解析 CSV 文件')
    return
  }
  try {
    const res = await productsApi.importItems(importItems.value)
    ElMessage.success(`已导入 ${res.inserted} 条`)
    importOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '导入失败')
  }
}

function exportCurrent() {
  const data = filtered.value
  const headers = ['id', 'name', 'category', 'price', 'stock', 'cold_chain_type', 'sales', 'rating', 'description', 'image_url']
  const content = toCsv(headers, data)
  downloadText(`products.export.${new Date().toISOString().slice(0, 10)}.csv`, content, 'text/csv;charset=utf-8')
}

async function loadDicts() {
  try {
    const dicts = await dictsApi.admin()
    coldChainOptions.value = dicts.cold_chain_type || []
    sortOptions.value = dicts.product_sort || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载字典失败')
  }
}

async function load() {
  loading.value = true
  try {
    const [categoryList, productList] = await Promise.all([
      productCategoriesApi.list({ active_only: true }),
      productsApi.list({
        search: filters.search || undefined,
        category: filters.category || undefined,
        sort: filters.sort || undefined,
        limit: 200,
        offset: 0,
      }),
    ])
    categories.value = categoryList
    rows.value = productList
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载商品失败')
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await loadDicts()
  await load()
})
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">商品管理</div>
        <div class="filters">
          <el-input v-model="filters.search" placeholder="搜索商品名称" clearable @change="load" />
          <el-select v-model="filters.category" placeholder="分类" @change="load">
            <el-option v-for="c in categoryFilterOptions" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
          <el-select v-model="filters.sort" placeholder="排序" @change="load">
            <el-option v-for="s in sortOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-button :icon="Icons.Refresh" @click="load">刷新</el-button>
          <el-button :icon="Icons.Download" @click="exportCurrent">导出</el-button>
          <el-button :icon="Icons.Upload" :disabled="!canImport" @click="openImport">导入</el-button>
          <el-button type="primary" :icon="Icons.Plus" :disabled="!canCreate" @click="openCreate">新建</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" v-loading="loading" stripe height="calc(100vh - 220px)">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" min-width="180" />
      <el-table-column prop="category" label="分类" width="120">
        <template #default="{ row }">
          {{ categoryLabelMap[row.category] || row.category || '—' }}
        </template>
      </el-table-column>
      <el-table-column prop="cold_chain_type" label="冷链类型" width="120">
        <template #default="{ row }">
          {{ coldChainLabelMap[row.cold_chain_type] || row.cold_chain_type || '—' }}
        </template>
      </el-table-column>
      <el-table-column label="价格" width="120">
        <template #default="{ row }">￥{{ Number(row.price).toFixed(2) }}</template>
      </el-table-column>
      <el-table-column label="库存" width="120">
        <template #default="{ row }">
          <el-tag :type="row.stock <= 0 ? 'danger' : row.stock < 20 ? 'warning' : 'success'" effect="light">
            {{ row.stock }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sales" label="销量" width="120" />
      <el-table-column prop="rating" label="评分" width="120" />
      <el-table-column label="总收入" width="140">
        <template #default="{ row }">￥{{ Number(row.sales_amount || 0).toFixed(2) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" :disabled="!canUpdate" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" :disabled="!canDelete" @click="removeRow(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-dialog v-model="dialogOpen" :title="dialogTitle" width="720px" @closed="resetForm" append-to-body align-center>
    <el-form label-width="100px">
      <el-form-item label="名称">
        <el-input v-model="form.name" placeholder="商品名称" />
      </el-form-item>
      <el-form-item label="分类">
        <el-select v-model="form.category" placeholder="选择分类" style="width: 100%">
          <el-option v-for="c in categoryOptions" :key="c.code" :label="c.name" :value="c.code" />
        </el-select>
      </el-form-item>
      <el-form-item label="冷链类型">
        <el-select v-model="form.cold_chain_type" placeholder="选择冷链类型" style="width: 100%">
          <el-option v-for="c in coldChainOptions" :key="c.value" :label="c.label" :value="c.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="价格">
        <el-input-number
          v-model="form.price"
          :min="0"
          :precision="2"
          controls-position="right"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item label="库存">
        <el-input-number v-model="form.stock" :min="0" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="销量">
        <el-input :model-value="String(currentSales)" disabled />
      </el-form-item>
      <el-form-item label="评分">
        <div class="form-stack">
          <div class="rate-row">
            <el-rate :model-value="Number(currentRating)" disabled allow-half />
            <span class="rate-val">{{ Number(currentRating).toFixed(1) }}</span>
          </div>
          <div class="hint">销量随订单完成自动累计；评分按用户评价自动计算平均值。</div>
        </div>
      </el-form-item>
      <el-form-item label="图片">
        <div class="image-row">
          <el-input v-model="form.image_url" placeholder="粘贴链接或上传图片" clearable />
          <input ref="imageInputRef" type="file" accept="image/*" @change="onPickImageFile" />
          <el-button :icon="Icons.Upload" class="upload-btn split-btn" :loading="uploadingImage" @click="triggerImagePick">
            上传图片
          </el-button>
        </div>
        <div v-if="form.image_url" class="image-preview">
          <img :src="form.image_url" alt="预览" />
        </div>
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="4" placeholder="可选" />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="dialogOpen = false">取消</el-button>
      <el-button type="primary" @click="submit">提交</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="importOpen" title="导入商品（CSV）" width="720px" append-to-body align-center>
    <div class="import-box">
      <div class="import-actions">
        <el-button :icon="Icons.Document" @click="downloadTemplate">下载模板</el-button>
        <label class="file-btn">
          <input type="file" accept=".csv,text/csv" @change="onPickImportFile" />
          <el-button :icon="Icons.Upload" class="split-btn">选择 CSV 文件</el-button>
        </label>
        <span v-if="importFileName" class="file-name">{{ importFileName }}</span>
      </div>

      <el-alert v-if="importErrors.length" type="error" title="解析失败" :closable="false" show-icon>
        <div class="error-list">
          <div v-for="(e, i) in importErrors.slice(0, 8)" :key="i">{{ e }}</div>
          <div v-if="importErrors.length > 8">…共 {{ importErrors.length }} 条错误</div>
        </div>
      </el-alert>

      <el-alert
        v-else-if="importItems.length"
        type="success"
        :title="`解析成功：${importItems.length} 条`"
        :closable="false"
        show-icon
      />

      <el-table v-if="importItems.length" :data="importItems.slice(0, 20)" size="small" height="280">
        <el-table-column prop="name" label="名称" min-width="160" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            {{ categoryLabelMap[row.category] || row.category || '—' }}
          </template>
        </el-table-column>
        <el-table-column prop="price" label="价格" width="120" />
        <el-table-column prop="stock" label="库存" width="120" />
        <el-table-column prop="cold_chain_type" label="冷链" width="120">
          <template #default="{ row }">
            {{ coldChainLabelMap[row.cold_chain_type] || row.cold_chain_type || '—' }}
          </template>
        </el-table-column>
      </el-table>
      <div v-if="importItems.length > 20" class="hint">仅预览前 20 条，实际会导入全部。</div>
    </div>

    <template #footer>
      <el-button @click="importOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!importItems.length" @click="confirmImport">开始导入</el-button>
    </template>
  </el-dialog>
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
.image-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 10px;
  width: 100%;
  align-items: center;
}
.image-row input[type='file'] {
  display: none;
}
.upload-btn {
  border-radius: 12px;
}
.split-btn {
  height: 36px;
  padding: 0 16px;
  border-radius: 12px;
  border: 1px solid rgba(15, 23, 42, 0.16);
  background: #fff;
  color: #0f172a;
  font-weight: 600;
  box-shadow: none;
}
.split-btn:hover {
  border-color: rgba(15, 23, 42, 0.3);
  color: #0b1220;
  background: #fff;
}
.split-btn:active {
  background: rgba(15, 23, 42, 0.04);
}
.split-btn :deep(.el-icon) {
  margin-right: 10px;
  padding-right: 10px;
  border-right: 1px solid rgba(15, 23, 42, 0.16);
  display: inline-flex;
  align-items: center;
}
.image-preview {
  margin-top: 10px;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid rgba(15, 23, 42, 0.08);
  background: rgba(15, 23, 42, 0.02);
  max-width: 240px;
}
.image-preview img {
  display: block;
  width: 100%;
  height: auto;
}
.rate-row {
  display: flex;
  align-items: center;
  gap: 10px;
}
.form-stack {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.rate-val {
  font-size: 12px;
  color: rgba(15, 23, 42, 0.7);
}
.hint {
  font-size: 12px;
  color: rgba(15, 23, 42, 0.55);
  margin-top: 6px;
}
.import-box {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.import-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.file-btn input {
  display: none;
}
.file-name {
  color: rgba(15, 23, 42, 0.65);
  font-size: 12px;
}
.error-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
</style>

