<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

import { deliveryPointsApi, type DeliveryPointCreate, type DeliveryPointUpdate } from '@/api/modules/deliveryPoints'
import type { DeliveryPoint } from '@/api/types'

const loading = ref(false)
const points = ref<DeliveryPoint[]>([])

const statusFilter = ref<string>('')

const filtered = computed(() => {
  if (!statusFilter.value) return points.value
  return points.value.filter((p) => p.status === statusFilter.value)
})

const dialogOpen = ref(false)
const dialogTitle = ref('新建配送点')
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
  dialogTitle.value = '新建配送点'
}

async function load() {
  loading.value = true
  try {
    points.value = await deliveryPointsApi.list({ limit: 500, offset: 0 })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载配送点失败')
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
  dialogTitle.value = `编辑：${p.name}`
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
    ElMessage.warning('请填写名称和地址')
    return
  }
  try {
    if (editingId.value == null) {
      await deliveryPointsApi.create(form)
      ElMessage.success('已创建')
    } else {
      const payload: DeliveryPointUpdate = { ...form }
      await deliveryPointsApi.update(editingId.value, payload)
      ElMessage.success('已更新')
    }
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}

onMounted(load)
</script>

<template>
  <el-card class="card" v-loading="loading">
    <template #header>
      <div class="header">
        <div class="title">配送点管理</div>
        <div class="actions">
          <el-select v-model="statusFilter" placeholder="状态筛选" style="width: 140px">
            <el-option label="全部" value="" />
            <el-option label="启用" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
          <el-button @click="load">刷新</el-button>
          <el-button type="primary" @click="openCreate">新建</el-button>
        </div>
      </div>
    </template>

    <el-table :data="filtered" stripe class="table">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" min-width="160" />
      <el-table-column prop="address" label="地址" min-width="220" show-overflow-tooltip />
      <el-table-column label="温控范围" width="140">
        <template #default="{ row }">
          {{ row.temperature_min }} ~ {{ row.temperature_max }} ℃
        </template>
      </el-table-column>
      <el-table-column prop="capacity" label="容量" width="110" />
      <el-table-column label="状态" width="110">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'info'" effect="light">
            {{ row.status === 'active' ? '启用' : row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="更新时间" width="170">
        <template #default="{ row }">
          {{ dayjs(row.updated_at).format('YYYY-MM-DD HH:mm') }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogOpen" :title="dialogTitle" width="640px" @closed="resetForm" append-to-body align-center>
      <el-form label-width="96px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="例如：浦东冷链仓" />
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="form.address" placeholder="详细地址" />
        </el-form-item>
        <el-form-item label="坐标">
          <div class="grid2">
            <el-input-number v-model="form.lat" :precision="6" :step="0.000001" controls-position="right" style="width: 100%" />
            <el-input-number v-model="form.lng" :precision="6" :step="0.000001" controls-position="right" style="width: 100%" />
          </div>
          <div class="hint">依次为：纬度 / 经度</div>
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="form.capacity" :min="0" controls-position="right" style="width: 100%" />
        </el-form-item>
        <el-form-item label="温控范围">
          <div class="grid2">
            <el-input-number v-model="form.temperature_min" :precision="1" :step="0.5" controls-position="right" style="width: 100%" />
            <el-input-number v-model="form.temperature_max" :precision="1" :step="0.5" controls-position="right" style="width: 100%" />
          </div>
          <div class="hint">依次为：最小温度 / 最大温度</div>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="启用" value="active" />
            <el-option label="停用" value="inactive" />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogOpen = false">取消</el-button>
        <el-button type="primary" @click="submit">提交</el-button>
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
