<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { productsApi, type ProductCreate, type ProductUpdate } from '@/api/modules/products'
import type { Product } from '@/api/types'
import { parseCsv, toCsv } from '@/utils/csv'
import { downloadText } from '@/utils/download'

const loading = ref(false)
const rows = ref<Product[]>([])

const filters = reactive({
  search: '',
  category: '',
  sort: '',
})

const categories = [
  { label: '全部', value: '' },
  { label: '水果', value: 'fruit' },
  { label: '海鲜', value: 'seafood' },
  { label: '乳制品', value: 'dairy' },
  { label: '肉类', value: 'meat' },
]

const sortOptions = [
  { label: '默认', value: '' },
  { label: '价格', value: 'price' },
  { label: '销量', value: 'sales' },
  { label: '评分', value: 'rating' },
]

const filtered = computed(() => rows.value)

const dialogOpen = ref(false)
const dialogTitle = ref('新建商品')
const editingId = ref<number | null>(null)

const form = reactive<ProductCreate>({
  name: '',
  category: '',
  price: 0,
  stock: 0,
  cold_chain_type: 'normal',
  rating: 0,
  sales: 0,
  description: '',
  image_url: null,
})

function resetForm() {
  form.name = ''
  form.category = ''
  form.price = 0
  form.stock = 0
  form.cold_chain_type = 'normal'
  form.rating = 0
  form.sales = 0
  form.description = ''
  form.image_url = null
  editingId.value = null
  dialogTitle.value = '新建商品'
}

function openCreate() {
  resetForm()
  dialogOpen.value = true
}

function openEdit(p: Product) {
  editingId.value = p.id
  dialogTitle.value = `编辑：${p.name}`
  form.name = p.name
  form.category = p.category
  form.price = Number(p.price)
  form.stock = Number(p.stock)
  form.cold_chain_type = p.cold_chain_type
  form.rating = Number(p.rating)
  form.sales = Number(p.sales)
  form.description = p.description || ''
  form.image_url = p.image_url ?? null
  dialogOpen.value = true
}

async function submit() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写商品名称')
    return
  }
  if (!form.category.trim()) {
    ElMessage.warning('请填写商品分类')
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
  try {
    await ElMessageBox.confirm(`确认删除商品「${p.name}」？`, '删除确认', {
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
  importOpen.value = true
  importFileName.value = ''
  importItems.value = []
  importErrors.value = []
}

function downloadTemplate() {
  const headers = ['name', 'category', 'price', 'stock', 'cold_chain_type', 'rating', 'sales', 'description', 'image_url']
  const example = [
    {
      name: '示例商品',
      category: 'fruit',
      price: 12.5,
      stock: 100,
      cold_chain_type: 'cold',
      rating: 4.6,
      sales: 20,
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
    if (!Number.isFinite(stock) || Number.isNaN(stock) || stock < 0) errors.push(`第 ${rowNo} 行：stock 不是有效数字`)

    items.push({
      name,
      category,
      price: Number.isNaN(price) ? 0 : price,
      stock: Number.isNaN(stock) ? 0 : Math.trunc(stock),
      cold_chain_type: coldChainType,
      rating: Number((r.rating || '').trim() || 0),
      sales: Math.trunc(Number((r.sales || '').trim() || 0)),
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
  const headers = ['id', 'name', 'category', 'price', 'stock', 'cold_chain_type', 'rating', 'sales', 'description', 'image_url']
  const content = toCsv(headers, data)
  downloadText(`products.export.${new Date().toISOString().slice(0, 10)}.csv`, content, 'text/csv;charset=utf-8')
}

async function load() {
  loading.value = true
  try {
    rows.value = await productsApi.list({
      search: filters.search || undefined,
      category: filters.category || undefined,
      sort: filters.sort || undefined,
      limit: 200,
      offset: 0,
    })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载商品失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">商品管理</div>
        <div class="filters">
          <el-input v-model="filters.search" placeholder="搜索商品名" clearable @change="load" />
          <el-select v-model="filters.category" placeholder="分类" @change="load">
            <el-option v-for="c in categories" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
          <el-select v-model="filters.sort" placeholder="排序" @change="load">
            <el-option v-for="s in sortOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-button :icon="Icons.Refresh" @click="load">刷新</el-button>
          <el-button :icon="Icons.Download" @click="exportCurrent">导出</el-button>
          <el-button :icon="Icons.Upload" @click="openImport">导入</el-button>
          <el-button type="primary" :icon="Icons.Plus" @click="openCreate">新建</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" v-loading="loading" stripe height="calc(100vh - 220px)">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" min-width="180" />
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column prop="cold_chain_type" label="冷链类型" width="120" />
      <el-table-column label="价格" width="120">
        <template #default="{ row }">¥{{ Number(row.price).toFixed(2) }}</template>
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
      <el-table-column label="操作" width="140" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" @click="removeRow(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-dialog v-model="dialogOpen" :title="dialogTitle" width="720px" @closed="resetForm">
    <el-form label-width="100px">
      <el-form-item label="名称">
        <el-input v-model="form.name" placeholder="商品名称" />
      </el-form-item>
      <el-form-item label="分类">
        <el-input v-model="form.category" placeholder="例如：fruit / seafood / dairy / meat" />
      </el-form-item>
      <el-form-item label="冷链类型">
        <el-input v-model="form.cold_chain_type" placeholder="例如：cold / frozen / normal" />
      </el-form-item>
      <el-form-item label="价格/库存">
        <div class="grid2">
          <el-input-number v-model="form.price" :min="0" :precision="2" controls-position="right" style="width: 100%" />
          <el-input-number v-model="form.stock" :min="0" controls-position="right" style="width: 100%" />
        </div>
      </el-form-item>
      <el-form-item label="评分/销量">
        <div class="grid2">
          <el-input-number v-model="form.rating" :min="0" :max="5" :precision="1" controls-position="right" style="width: 100%" />
          <el-input-number v-model="form.sales" :min="0" controls-position="right" style="width: 100%" />
        </div>
      </el-form-item>
      <el-form-item label="图片URL">
        <el-input v-model="form.image_url" placeholder="可选" clearable />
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

  <el-dialog v-model="importOpen" title="导入商品（CSV）" width="720px">
    <div class="import-box">
      <div class="import-actions">
        <el-button :icon="Icons.Document" @click="downloadTemplate">下载模板</el-button>
        <label class="file-btn">
          <input type="file" accept=".csv,text/csv" @change="onPickImportFile" />
          <el-button type="primary" :icon="Icons.Upload">选择 CSV 文件</el-button>
        </label>
        <span v-if="importFileName" class="file-name">{{ importFileName }}</span>
      </div>

      <el-alert
        v-if="importErrors.length"
        type="error"
        title="解析失败"
        :closable="false"
        show-icon
      >
        <div class="error-list">
          <div v-for="(e, i) in importErrors.slice(0, 8)" :key="i">{{ e }}</div>
          <div v-if="importErrors.length > 8">……共 {{ importErrors.length }} 条错误</div>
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
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column prop="price" label="价格" width="120" />
        <el-table-column prop="stock" label="库存" width="120" />
        <el-table-column prop="cold_chain_type" label="冷链" width="120" />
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
.grid2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  width: 100%;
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
  flex-wrap: wrap;
}
.file-btn input[type='file'] {
  display: none;
}
.file-name {
  color: rgba(15, 23, 42, 0.7);
  font-size: 13px;
}
.error-list {
  font-size: 13px;
  line-height: 1.6;
}
.hint {
  font-size: 12px;
  color: rgba(15, 23, 42, 0.55);
}
</style>
