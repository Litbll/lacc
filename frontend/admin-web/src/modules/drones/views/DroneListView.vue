<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import { dictsApi } from '@/api/modules/dicts'
import { dronesApi, type DroneCreate } from '@/api/modules/drones'
import type { DictOption, Drone } from '@/api/types'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const rows = ref<Drone[]>([])
const dialogOpen = ref(false)
const dialogTitle = ref('鏂板鏃犱汉鏈?)
const creating = ref(false)

async function loadDicts() {
  try {
    const dicts = await dictsApi.admin()
    statusOptions.value = dicts.drone_status || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载状态字典失败')
  }
}

async function load() {
  loading.value = true
  try {
    rows.value = await dronesApi.list()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鍔犺浇鏃犱汉鏈哄け璐?)
  } finally {
    loading.value = false
  }
}

function openDetail(row: Drone) {
  router.push({ name: 'droneDetail', params: { id: String(row.id) } })
}

const canManage = computed(() => {
  const perms = auth.account?.permissions ?? []
  const roleCodes = auth.account?.role_codes ?? []
  return (
    auth.account?.role === 'admin' ||
    roleCodes.includes('super_admin') ||
    perms.includes('*') ||
    perms.includes('delivery:manage')
  )
})

const statusOptions = ref<DictOption[]>([])
const statusMap = computed(() => {
  const map: Record<string, DictOption> = {}
  for (const item of statusOptions.value) {
    map[item.value] = item
  }
  return map
})
const statusLabel = (v: string) => statusMap.value[v]?.label ?? v

const form = reactive<DroneCreate>({
  drone_code: '',
  sn_code: '',
  status: 'idle',
  battery_pct: 100,
  payload_capacity_kg: 2,
})

function resetForm() {
  form.drone_code = ''
  form.sn_code = ''
  form.status = 'idle'
  form.battery_pct = 100
  form.payload_capacity_kg = 2
}

function openCreate() {
  resetForm()
  dialogOpen.value = true
}

async function submit() {
  if (!form.drone_code.trim()) {
    ElMessage.warning('璇疯緭鍏ユ棤浜烘満缂栧彿')
    return
  }
  if (!form.sn_code.trim()) {
    ElMessage.warning('璇疯緭鍏?S/N 鐮?)
    return
  }
  if (!canManage.value) {
    ElMessage.warning('褰撳墠璐﹀彿娌℃湁娣诲姞鏉冮檺')
    return
  }
  creating.value = true
  try {
    await dronesApi.create({
      drone_code: form.drone_code.trim(),
      sn_code: form.sn_code.trim(),
      status: form.status,
      battery_pct: Number(form.battery_pct),
      payload_capacity_kg: Number(form.payload_capacity_kg),
    })
    ElMessage.success('宸叉柊澧炴棤浜烘満')
    dialogOpen.value = false
    await load()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '鏂板澶辫触')
  } finally {
    creating.value = false
  }
}

onMounted(() => {
  loadDicts()
  load()
})
</script>

<template>
  <el-card class="card">
    <template #header>
      <div class="header">
        <div class="title">鏃犱汉鏈轰腑蹇?/div>
        <div class="header__actions">
          <el-button @click="load">鍒锋柊</el-button>
          <el-button v-if="canManage" type="primary" @click="openCreate">鏂板鏃犱汉鏈?/el-button>
        </div>
      </div>
    </template>

    <el-table :data="rows" v-loading="loading" stripe height="calc(100vh - 220px)" @row-dblclick="openDetail">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="drone_code" label="缂栧彿" width="140" />
      <el-table-column prop="sn_code" label="S/N鐮? min-width="180" show-overflow-tooltip />
      <el-table-column prop="status" label="鐘舵€? width="140">
        <template #default="{ row }">
          <el-tag
            size="small"
            :type="row.status === 'in_flight' ? 'success' : row.status === 'maintenance' ? 'warning' : row.status === 'offline' ? 'info' : ''"
            effect="light"
          >
            {{ statusLabel(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="鐢甸噺(%)" width="160">
        <template #default="{ row }">
          <el-progress
            v-if="row.battery_pct !== null && row.battery_pct !== undefined"
            :percentage="row.battery_pct"
            :stroke-width="10"
            :status="row.battery_pct < 20 ? 'exception' : row.battery_pct < 50 ? 'warning' : 'success'"
          />
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="payload_capacity_kg" label="杞介噸(kg)" width="120" />
      <el-table-column prop="last_seen_at" label="鏈€鍚庡湪绾? min-width="180" />
      <el-table-column label="鎿嶄綔" width="120" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="openDetail(row)">璇︽儏</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-dialog v-model="dialogOpen" :title="dialogTitle" width="520px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="鏃犱汉鏈虹紪鍙?>
        <el-input v-model="form.drone_code" placeholder="渚嬪锛欴R-092" />
      </el-form-item>
      <el-form-item label="S/N鐮?>
        <el-input v-model="form.sn_code" placeholder="渚嬪锛歋N-LACC-DR-0092" />
      </el-form-item>
      <el-form-item label="鐘舵€?>
        <el-select v-model="form.status" placeholder="閫夋嫨鐘舵€? style="width: 100%">
          <el-option v-for="s in statusOptions" :key="s.value" :label="s.label" :value="s.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="鐢甸噺(%)">
        <el-input-number v-model="form.battery_pct" :min="0" :max="100" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="杞介噸(kg)">
        <el-input-number v-model="form.payload_capacity_kg" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="dialogOpen = false">鍙栨秷</el-button>
      <el-button type="primary" :loading="creating" @click="submit">鎻愪氦</el-button>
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
.header__actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>

