<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

import { dictsApi } from '@/api/modules/dicts'
import { deliveryPointsApi, type DeliveryPointCreate, type DeliveryPointUpdate } from '@/api/modules/deliveryPoints'
import type { DeliveryPoint, DictOption } from '@/api/types'

const loading = ref(false)
const points = ref<DeliveryPoint[]>([])

const statusFilter = ref<string>('')
const statusOptions = ref<DictOption[]>([])
const statusAllOption = ref<DictOption | null>(null)
const statusMap = computed(() => {
  const map: Record<string, DictOption> = {}
  for (const item of statusOptions.value) {
    map[item.value] = item
  }
  return map
})
const statusFilterOptions = computed(() => {
  const list: DictOption[] = []
  if (statusAllOption.value) list.push(statusAllOption.value)
  return list.concat(statusOptions.value)
})

const filtered = computed(() => {
  if (!statusFilter.value) return points.value
  return points.value.filter((p) => p.status === statusFilter.value)
})

const dialogOpen = ref(false)
const dialogTitle = ref('鏂板缓閰嶉€佺偣')
const editingId = ref<number | null>(null)

const form = reactive<DeliveryPointCreate>({
  name: '',
  address: '',
  lat: 0,
  lng: 0,
  capacity: 0,
  temperature_min: 0,
  temperature_max: 8,
  status: 'active',
})

function resetForm() {
  form.name = ''
  form.address = ''
  form.lat = 0
  form.lng = 0
  form.capacity = 0
  form.temperature_min = 0
  form.temperature_max = 8
  form.status = 'active'
  editingId.value = null
  dialogTitle.value = '鏂板缓閰嶉€佺偣'
}

async function loadDicts() {
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.delivery_point_status || []
    statusAllOption.value = dicts.common_all || null
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}

async function load() {
  loading.value = true
  try {
    points.value = await deliveryPointsApi.list({ limit: 500, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鍔犺浇閰嶉€佺偣澶辫触')
  } finally {
    loading.value = false
  }
}

function openCreate() {
  resetForm()
  dialogOpen.value = true
}

function openEdit(p: DeliveryPoint) {
  editingId.value = p.id
  dialogTitle.value = `缂栬緫锛?{p.name}`
  form.name = p.name
  form.address = p.address
  form.lat = p.lat
  form.lng = p.lng
  form.capacity = p.capacity
  form.temperature_min = p.temperature_min
  form.temperature_max = p.temperature_max
  form.status = p.status
  dialogOpen.value = true
}

async function submit() {
  if (!form.name.trim() || !form.address.trim()) {
    ElMessage.warning('璇峰～鍐欏悕绉板拰鍦板潃')
    return
  }
  try {
    if (editingId.value == null) {
      await deliveryPointsApi.create(form)
      ElMessage.success('宸插垱寤?)
    } else {
      const payload: DeliveryPointUpdate = { ...form }
      await deliveryPointsApi.update(editingId.value, payload)
      ElMessage.success('宸叉洿鏂?)
    }
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鎻愪氦澶辫触')
  }
}

onMounted(() => {
  loadDicts()
  load()
})
</script>

<template>
  <el-card class="card" v-loading="loading">
    <template #header>
      <div class="header">
        <div class="title">閰嶉€佺偣绠＄悊</div>
        <div class="actions">
          <el-select v-model="statusFilter" placeholder="状态筛选" style="width: 140px">
            <el-option v-for="s in statusFilterOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
          <el-button @click="load">鍒锋柊</el-button>
          <el-button type="primary" @click="openCreate">鏂板缓</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" stripe class="table">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="鍚嶇О" min-width="160" />
      <el-table-column prop="address" label="鍦板潃" min-width="220" show-overflow-tooltip />
      <el-table-column label="娓╂帶鑼冨洿" width="140">
        <template #default="{ row }">
          {{ row.temperature_min }} ~ {{ row.temperature_max }} 鈩?        </template>
      </el-table-column>
      <el-table-column prop="capacity" label="瀹归噺" width="110" />
      <el-table-column label="鐘舵€? width="110">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'info'" effect="light">
            {{ statusMap[row.status]?.label || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="鏇存柊鏃堕棿" width="170">
        <template #default="{ row }">
          {{ dayjs(row.updated_at).format('YYYY-MM-DD HH:mm') }}
        </template>
      </el-table-column>
      <el-table-column label="鎿嶄綔" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">缂栬緫</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="640px" @closed="resetForm" append-to-body align-center>
      <el-form label-width="96px">
        <el-form-item label="鍚嶇О">
          <el-input v-model="form.name" placeholder="渚嬪锛氭郸涓滃喎閾句粨" />
        </el-form-item>
        <el-form-item label="鍦板潃">
          <el-input v-model="form.address" placeholder="璇︾粏鍦板潃" />
        </el-form-item>
        <el-form-item label="鍧愭爣">
          <div class="grid2">
            <el-input-number v-model="form.lat" :precision="6" :step="0.000001" controls-position="right" style="width: 100%" />
            <el-input-number v-model="form.lng" :precision="6" :step="0.000001" controls-position="right" style="width: 100%" />
          </div>
          <div class="hint">渚濇涓猴細绾害 / 缁忓害</div>
        </el-form-item>
        <el-form-item label="瀹归噺">
          <el-input-number v-model="form.capacity" :min="0" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item label="娓╂帶鑼冨洿">
          <div class="grid2">
            <el-input-number v-model="form.temperature_min" :precision="1" :step="0.5" controls-position="right" style="width: 100%" />
            <el-input-number v-model="form.temperature_max" :precision="1" :step="0.5" controls-position="right" style="width: 100%" />
          </div>
          <div class="hint">渚濇涓猴細鏈€灏忔俯搴?/ 鏈€澶ф俯搴?/div>
        </el-form-item>
        <el-form-item label="鐘舵€?>
          <el-select v-model="form.status" style="width: 100%">
            <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogOpen = false">鍙栨秷</el-button>
        <el-button type="primary" @click="submit">鎻愪氦</el-button>
      </template>
    </el-dialog>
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
.actions {
  display: inline-flex;
  gap: 10px;
  align-items: center;
}
.grid2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  width: 100%;
}
.hint {
  font-size: 12px;
  color: rgba(15, 23, 42, 0.6);
  margin-top: 6px;
}
.table {
  border-radius: 12px;
  overflow: hidden;
}
</style>

