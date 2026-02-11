<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { financeApi, type FinanceEntryCreate, type FinanceReconciliationCreate } from '@/api/modules/finance'
import type { FinanceEntry, FinanceReconciliation, FinanceSummary } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const { can } = usePermissions()
const canRead = computed(() => can('finance:read'))
const canManage = computed(() => can('finance:manage'))

const summary = ref<FinanceSummary | null>(null)
const entries = ref<FinanceEntry[]>([])
const reconciliations = ref<FinanceReconciliation[]>([])
const loading = reactive({ summary: false, entries: false, reconciliations: false })

const dateRange = ref<[Date, Date] | null>(null)
const entryDialogOpen = ref(false)
const reconDialogOpen = ref(false)

type EntryForm = Omit<FinanceEntryCreate, 'occurred_at'> & { occurred_at: Date | null }

const entryForm = reactive<EntryForm>({
  entry_type: 'cost',
  amount: 0,
  occurred_at: null,
  notes: '',
  source_type: '',
  source_id: null,
})

const reconRange = ref<[Date, Date] | null>(null)
const reconNotes = ref('')

const entryTypeOptions = [
  { value: 'income', label: '收入', tag: 'success' },
  { value: 'cost', label: '成本', tag: 'warning' },
  { value: 'adjustment', label: '调整', tag: 'info' },
]

function formatDate(value?: Date | null) {
  if (!value) return undefined
  return value.toISOString().slice(0, 10)
}

function formatDateTime(value?: Date | null) {
  if (!value) return undefined
  return value.toISOString()
}

const summaryCards = computed(() => {
  const totals = summary.value?.totals
  return [
    { label: '收入', value: totals?.income ?? 0, color: '#16a34a' },
    { label: '成本', value: totals?.cost ?? 0, color: '#f97316' },
    { label: '利润', value: totals?.profit ?? 0, color: '#6366f1' },
    { label: '调整', value: totals?.adjustment ?? 0, color: '#0ea5e9' },
  ]
})

function entryTypeLabel(value: string) {
  return entryTypeOptions.find((o) => o.value === value)?.label || value
}

function entryTypeTag(value: string) {
  return entryTypeOptions.find((o) => o.value === value)?.tag || 'info'
}

async function loadSummary() {
  if (!canRead.value) return
  loading.summary = true
  try {
    const params = dateRange.value
      ? { start: formatDate(dateRange.value[0]), end: formatDate(dateRange.value[1]) }
      : undefined
    summary.value = await financeApi.summary(params)
  } catch (e) {
    ElMessage.error('加载财务汇总失败')
  } finally {
    loading.summary = false
  }
}

async function loadEntries() {
  if (!canRead.value) return
  loading.entries = true
  try {
    const params = dateRange.value
      ? { start: formatDate(dateRange.value[0]), end: formatDate(dateRange.value[1]) }
      : undefined
    entries.value = await financeApi.listEntries(params)
  } catch (e) {
    ElMessage.error('加载财务流水失败')
  } finally {
    loading.entries = false
  }
}

async function loadReconciliations() {
  if (!canRead.value) return
  loading.reconciliations = true
  try {
    reconciliations.value = await financeApi.listReconciliations()
  } catch (e) {
    ElMessage.error('加载对账记录失败')
  } finally {
    loading.reconciliations = false
  }
}

async function refresh() {
  await Promise.all([loadSummary(), loadEntries(), loadReconciliations()])
}

function openEntryDialog() {
  entryForm.entry_type = 'cost'
  entryForm.amount = 0
  entryForm.occurred_at = null
  entryForm.notes = ''
  entryForm.source_type = ''
  entryForm.source_id = null
  entryDialogOpen.value = true
}

async function submitEntry() {
  if (!entryForm.entry_type || !Number.isFinite(Number(entryForm.amount))) {
    ElMessage.warning('请填写完整的流水信息')
    return
  }
  try {
    await financeApi.createEntry({
      ...entryForm,
      amount: Number(entryForm.amount),
      occurred_at: formatDateTime(entryForm.occurred_at),
      source_type: entryForm.source_type || null,
      notes: entryForm.notes || null,
      source_id: entryForm.source_id || null,
    })
    ElMessage.success('已新增流水')
    entryDialogOpen.value = false
    await refresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '新增失败')
  }
}

function openReconciliationDialog() {
  reconRange.value = dateRange.value ? [...dateRange.value] : null
  reconNotes.value = ''
  reconDialogOpen.value = true
}

async function submitReconciliation() {
  if (!reconRange.value) {
    ElMessage.warning('请选择对账周期')
    return
  }
  const payload: FinanceReconciliationCreate = {
    period_start: formatDate(reconRange.value[0]) || '',
    period_end: formatDate(reconRange.value[1]) || '',
    notes: reconNotes.value || null,
  }
  try {
    await financeApi.createReconciliation(payload)
    ElMessage.success('对账记录已生成')
    reconDialogOpen.value = false
    await loadReconciliations()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '生成失败')
  }
}

async function closeReconciliation(row: FinanceReconciliation) {
  try {
    await ElMessageBox.confirm(`确认关闭 ${row.period_start} ~ ${row.period_end} 的对账记录？`, '关闭确认', {
      type: 'warning',
      confirmButtonText: '关闭',
      cancelButtonText: '取消',
    })
    await financeApi.closeReconciliation(row.id, {})
    ElMessage.success('对账已关闭')
    await loadReconciliations()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '关闭失败')
  }
}

onMounted(() => {
  const today = new Date()
  const start = new Date()
  start.setDate(today.getDate() - 29)
  dateRange.value = [start, today]
  refresh()
})
</script>

<template>
  <div class="page">
    <div class="toolbar">
      <div class="toolbar__left">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </div>
      <div class="toolbar__right">
        <el-button :icon="Icons.Refresh" @click="refresh">刷新</el-button>
        <el-button type="primary" :disabled="!canManage" @click="openEntryDialog">新增流水</el-button>
        <el-button type="primary" plain :disabled="!canManage" @click="openReconciliationDialog">生成对账</el-button>
      </div>
    </div>

    <div class="summary-grid">
      <el-card v-for="item in summaryCards" :key="item.label" shadow="never" class="summary-card">
        <div class="summary-title">{{ item.label }}</div>
        <div class="summary-value" :style="{ color: item.color }">
          {{ Number(item.value).toFixed(2) }}
        </div>
      </el-card>
    </div>

    <div class="panel-grid">
      <el-card shadow="never" class="panel">
        <template #header>
          <div class="panel-header">
            <span>财务流水</span>
          </div>
        </template>
        <el-table :data="entries" v-loading="loading.entries" height="360">
          <el-table-column prop="entry_type" label="类型" width="100">
            <template #default="{ row }">
              <el-tag :type="entryTypeTag(row.entry_type)" effect="light">{{ entryTypeLabel(row.entry_type) }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="amount" label="金额" width="120" />
          <el-table-column prop="occurred_at" label="发生时间" min-width="160" />
          <el-table-column prop="source_type" label="来源" width="120" />
          <el-table-column prop="notes" label="备注" min-width="200" show-overflow-tooltip />
        </el-table>
      </el-card>

      <el-card shadow="never" class="panel">
        <template #header>
          <div class="panel-header">
            <span>对账记录</span>
          </div>
        </template>
        <el-table :data="reconciliations" v-loading="loading.reconciliations" height="360">
          <el-table-column prop="period_start" label="开始" width="110" />
          <el-table-column prop="period_end" label="结束" width="110" />
          <el-table-column prop="income_total" label="收入" width="100" />
          <el-table-column prop="cost_total" label="成本" width="100" />
          <el-table-column prop="profit_total" label="利润" width="100" />
          <el-table-column prop="status" label="状态" width="90" />
          <el-table-column label="操作" width="120" fixed="right" align="center">
            <template #default="{ row }">
              <el-button
                v-if="row.status === 'open'"
                size="small"
                type="primary"
                :disabled="!canManage"
                @click="closeReconciliation(row)"
              >
                关闭
              </el-button>
              <span v-else>已关闭</span>
            </template>
          </el-table-column>
        </el-table>
      </el-card>
    </div>
  </div>

  <el-dialog v-model="entryDialogOpen" title="新增流水" width="520px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="类型">
        <el-select v-model="entryForm.entry_type" placeholder="选择类型" style="width: 100%">
          <el-option v-for="o in entryTypeOptions" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="金额">
        <el-input-number v-model="entryForm.amount" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="发生时间">
        <el-date-picker v-model="entryForm.occurred_at" type="datetime" placeholder="可选" style="width: 100%" />
      </el-form-item>
      <el-form-item label="来源">
        <el-input v-model="entryForm.source_type" placeholder="例如：manual" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="entryForm.notes" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="entryDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canManage" @click="submitEntry">提交</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="reconDialogOpen" title="生成对账记录" width="520px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="周期">
        <el-date-picker
          v-model="reconRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        />
      </el-form-item>
      <el-form-item label="备注">
        <el-input v-model="reconNotes" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="reconDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canManage" @click="submitReconciliation">生成</el-button>
    </template>
  </el-dialog>
</template>

<style scoped lang="scss">
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.summary-card {
  border-radius: 12px;
}

.summary-title {
  font-size: 14px;
  color: #64748b;
  margin-bottom: 6px;
}

.summary-value {
  font-size: 22px;
  font-weight: 800;
}

.panel-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.panel {
  border-radius: 14px;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 700;
}

@media (max-width: 1200px) {
  .summary-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .panel-grid {
    grid-template-columns: 1fr;
  }
}
</style>
