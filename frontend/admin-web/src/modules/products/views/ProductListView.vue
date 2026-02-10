<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { dictsApi } from '@/api/modules/dicts'
import { productCategoriesApi } from '@/api/modules/productCategories'
import { filesApi } from '@/api/modules/files'
import { productsApi, type ProductCreate, type ProductUpdate } from '@/api/modules/products'
import type { DictOption, Product, ProductCategory } from '@/api/types'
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
  { label: '鍏ㄩ儴', value: '' },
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
const dialogTitle = ref('鏂板缓鍟嗗搧')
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

const imageInputRef = ref<HTMLInputElement | null>(null)
const uploadingImage = ref(false)

function resetForm() {
  form.name = ''
  form.category = ''
  form.price = 0
  form.stock = 0
  form.cold_chain_type = 'normal'
  form.description = ''
  form.image_url = null
  editingId.value = null
  dialogTitle.value = '鏂板缓鍟嗗搧'
}

function openCreate() {
  resetForm()
  dialogOpen.value = true
}

function openEdit(p: Product) {
  editingId.value = p.id
  dialogTitle.value = `缂栬緫锛?{p.name}`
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
    ElMessage.warning('璇烽€夋嫨鍥剧墖鏂囦欢')
    input.value = ''
    return
  }
  if (file.size > 2 * 1024 * 1024) {
    ElMessage.warning('鍥剧墖澶у皬璇锋帶鍒跺湪 2MB 浠ュ唴')
    input.value = ''
    return
  }
  uploadingImage.value = true
  try {
    const res = await filesApi.uploadPublicImage(file)
    form.image_url = res.url
    ElMessage.success('鍥剧墖宸蹭笂浼?)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '涓婁紶澶辫触')
  } finally {
    uploadingImage.value = false
  }
  input.value = ''
}

async function submit() {
  if (!form.name.trim()) {
    ElMessage.warning('璇峰～鍐欏晢鍝佸悕绉?)
    return
  }
  if (!form.category.trim()) {
    ElMessage.warning('璇峰～鍐欏晢鍝佸垎绫?)
    return
  }
  try {
    if (editingId.value == null) {
      await productsApi.create(form)
      ElMessage.success('宸插垱寤?)
    } else {
      const payload: ProductUpdate = { ...form }
      await productsApi.update(editingId.value, payload)
      ElMessage.success('宸叉洿鏂?)
    }
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鎻愪氦澶辫触')
  }
}

async function removeRow(p: Product) {
  try {
    await ElMessageBox.confirm(`纭鍒犻櫎鍟嗗搧銆?{p.name}銆嶏紵`, '鍒犻櫎纭', {
      type: 'warning',
      confirmButtonText: '鍒犻櫎',
      cancelButtonText: '鍙栨秷',
    })
    await productsApi.remove(p.id)
    ElMessage.success('宸插垹闄?)
    await load()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '鍒犻櫎澶辫触')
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
  const sampleCategory = categories.value.find((c) => c.is_active)?.code || 'fruit'
  const headers = ['name', 'category', 'price', 'stock', 'cold_chain_type', 'description', 'image_url']
  const example = [
    {
      name: '绀轰緥鍟嗗搧',
      category: sampleCategory,
      price: 12.5,
      stock: 100,
      cold_chain_type: 'cold',
      description: '鍙€夛紝鏀寔閫楀彿/鎹㈣璇风敤鍙屽紩鍙峰寘瑁?,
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
    importErrors.value = ['CSV 涓虹┖鎴栨棤琛ㄥご']
    return
  }

  const normalizedHeaders = new Set(headers.map((h) => h.trim()))
  for (const required of ['name', 'category', 'price', 'stock', 'cold_chain_type']) {
    if (!normalizedHeaders.has(required)) {
      importErrors.value = [`缂哄皯蹇呭～鍒楋細${required}`]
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

    if (!name) errors.push(`绗?${rowNo} 琛岋細name 涓嶈兘涓虹┖`)
    if (!category) errors.push(`绗?${rowNo} 琛岋細category 涓嶈兘涓虹┖`)
    if (Number.isNaN(price) || price < 0) errors.push(`绗?${rowNo} 琛岋細price 涓嶆槸鏈夋晥鏁板瓧`)
    if (!Number.isFinite(stock) || Number.isNaN(stock) || stock < 0) errors.push(`绗?${rowNo} 琛岋細stock 涓嶆槸鏈夋晥鏁板瓧`)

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
    ElMessage.warning('璇峰厛閫夋嫨骞惰В鏋?CSV 鏂囦欢')
    return
  }
  try {
    const res = await productsApi.importItems(importItems.value)
    ElMessage.success(`宸插鍏?${res.inserted} 鏉)
    importOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '瀵煎叆澶辫触')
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
    ElMessage.error(e?.response?.data?.detail || '鍔犺浇鍟嗗搧澶辫触')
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
        <div class="title">鍟嗗搧绠＄悊</div>
        <div class="filters">
          <el-input v-model="filters.search" placeholder="鎼滅储鍟嗗搧鍚? clearable @change="load" />
          <el-select v-model="filters.category" placeholder="鍒嗙被" @change="load">
            <el-option v-for="c in categoryFilterOptions" :key="c.value" :label="c.label" :value="c.value" />
          </el-select>
          <el-select v-model="filters.sort" placeholder="鎺掑簭" @change="load">
            <el-option v-for="s in sortOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-button :icon="Icons.Refresh" @click="load">鍒锋柊</el-button>
          <el-button :icon="Icons.Download" @click="exportCurrent">瀵煎嚭</el-button>
          <el-button :icon="Icons.Upload" @click="openImport">瀵煎叆</el-button>
          <el-button type="primary" :icon="Icons.Plus" @click="openCreate">鏂板缓</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" v-loading="loading" stripe height="calc(100vh - 220px)">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="鍚嶇О" min-width="180" />
      <el-table-column prop="category" label="鍒嗙被" width="120">
        <template #default="{ row }">
          {{ categoryLabelMap[row.category] || row.category || '鈥? }}
        </template>
      </el-table-column>
      <el-table-column prop="cold_chain_type" label="鍐烽摼绫诲瀷" width="120">
        <template #default="{ row }">
          {{ coldChainLabelMap[row.cold_chain_type] || row.cold_chain_type || '鈥? }}
        </template>
      </el-table-column>
      <el-table-column label="浠锋牸" width="120">
        <template #default="{ row }">楼{{ Number(row.price).toFixed(2) }}</template>
      </el-table-column>
      <el-table-column label="搴撳瓨" width="120">
        <template #default="{ row }">
          <el-tag :type="row.stock <= 0 ? 'danger' : row.stock < 20 ? 'warning' : 'success'" effect="light">
            {{ row.stock }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sales" label="閿€閲? width="120" />
      <el-table-column prop="rating" label="璇勫垎" width="120" />
      <el-table-column label="鎿嶄綔" width="140" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">缂栬緫</el-button>
          <el-button link type="danger" @click="removeRow(row)">鍒犻櫎</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-dialog v-model="dialogOpen" :title="dialogTitle" width="720px" @closed="resetForm" append-to-body align-center>
    <el-form label-width="100px">
      <el-form-item label="鍚嶇О">
        <el-input v-model="form.name" placeholder="鍟嗗搧鍚嶇О" />
      </el-form-item>
      <el-form-item label="鍒嗙被">
        <el-select v-model="form.category" placeholder="閫夋嫨鍒嗙被" style="width: 100%">
          <el-option v-for="c in categoryOptions" :key="c.code" :label="c.name" :value="c.code" />
        </el-select>
      </el-form-item>
      <el-form-item label="鍐烽摼绫诲瀷">
        <el-select v-model="form.cold_chain_type" placeholder="閫夋嫨鍐烽摼绫诲瀷" style="width: 100%">
          <el-option v-for="c in coldChainOptions" :key="c.value" :label="c.label" :value="c.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="浠锋牸">
        <el-input-number
          v-model="form.price"
          :min="0"
          :precision="2"
          controls-position="right"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item label="搴撳瓨">
        <el-input-number v-model="form.stock" :min="0" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="閿€閲?>
        <el-input
          :model-value="String(editingId == null ? 0 : (rows.find(r => r.id === editingId)?.sales ?? 0))"
          disabled
        />
      </el-form-item>
      <el-form-item label="璇勫垎">
        <div class="form-stack">
          <div class="rate-row">
            <el-rate :model-value="Number(editingId == null ? 0 : (rows.find(r => r.id === editingId)?.rating ?? 0))" disabled allow-half />
            <span class="rate-val">
              {{ Number(editingId == null ? 0 : (rows.find(r => r.id === editingId)?.rating ?? 0)).toFixed(1) }}
            </span>
          </div>
          <div class="hint">閿€閲忛殢璁㈠崟瀹屾垚鑷姩绱锛涜瘎鍒嗘寜鐢ㄦ埛璇勪环鑷姩璁＄畻骞冲潎鍊笺€?/div>
        </div>
      </el-form-item>
      <el-form-item label="鍥剧墖">
        <div class="image-row">
          <el-input v-model="form.image_url" placeholder="鏀寔绮樿创閾炬帴鎴栦笂浼犲浘鐗? clearable />
          <input ref="imageInputRef" type="file" accept="image/*" @change="onPickImageFile" />
          <el-button :icon="Icons.Upload" class="upload-btn split-btn" :loading="uploadingImage" @click="triggerImagePick">
            涓婁紶鍥剧墖
          </el-button>
        </div>
        <div v-if="form.image_url" class="image-preview">
          <img :src="form.image_url" alt="棰勮" />
        </div>
      </el-form-item>
      <el-form-item label="鎻忚堪">
        <el-input v-model="form.description" type="textarea" :rows="4" placeholder="鍙€? />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="dialogOpen = false">鍙栨秷</el-button>
      <el-button type="primary" @click="submit">鎻愪氦</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="importOpen" title="瀵煎叆鍟嗗搧锛圕SV锛? width="720px" append-to-body align-center>
    <div class="import-box">
      <div class="import-actions">
        <el-button :icon="Icons.Document" @click="downloadTemplate">涓嬭浇妯℃澘</el-button>
        <label class="file-btn">
          <input type="file" accept=".csv,text/csv" @change="onPickImportFile" />
          <el-button :icon="Icons.Upload" class="split-btn">閫夋嫨 CSV 鏂囦欢</el-button>
        </label>
        <span v-if="importFileName" class="file-name">{{ importFileName }}</span>
      </div>

      <el-alert
        v-if="importErrors.length"
        type="error"
        title="瑙ｆ瀽澶辫触"
        :closable="false"
        show-icon
      >
        <div class="error-list">
          <div v-for="(e, i) in importErrors.slice(0, 8)" :key="i">{{ e }}</div>
          <div v-if="importErrors.length > 8">鈥︹€﹀叡 {{ importErrors.length }} 鏉￠敊璇?/div>
        </div>
      </el-alert>

      <el-alert
        v-else-if="importItems.length"
        type="success"
        :title="`瑙ｆ瀽鎴愬姛锛?{importItems.length} 鏉"
        :closable="false"
        show-icon
      />

      <el-table v-if="importItems.length" :data="importItems.slice(0, 20)" size="small" height="280">
        <el-table-column prop="name" label="鍚嶇О" min-width="160" />
        <el-table-column prop="category" label="鍒嗙被" width="120">
          <template #default="{ row }">
            {{ categoryLabelMap[row.category] || row.category || '鈥? }}
          </template>
        </el-table-column>
        <el-table-column prop="price" label="浠锋牸" width="120" />
        <el-table-column prop="stock" label="搴撳瓨" width="120" />
        <el-table-column prop="cold_chain_type" label="鍐烽摼" width="120">
          <template #default="{ row }">
            {{ coldChainLabelMap[row.cold_chain_type] || row.cold_chain_type || '鈥? }}
          </template>
        </el-table-column>
      </el-table>
      <div v-if="importItems.length > 20" class="hint">浠呴瑙堝墠 20 鏉★紝瀹為檯浼氬鍏ュ叏閮ㄣ€?/div>
    </div>

    <template #footer>
      <el-button @click="importOpen = false">鍙栨秷</el-button>
      <el-button type="primary" :disabled="!importItems.length" @click="confirmImport">寮€濮嬪鍏?/el-button>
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
</style>

