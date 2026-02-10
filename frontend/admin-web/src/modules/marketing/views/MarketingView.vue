<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import { dictsApi } from '@/api/modules/dicts'
import { marketingApi, type CampaignCreate, type CouponTemplateCreate } from '@/api/modules/marketing'
import type { CouponIssue, CouponTemplate, DictOption, MarketingCampaign } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'

const { can } = usePermissions()
const canCampaignManage = computed(() => can('marketing:campaign:manage'))
const canCouponManage = computed(() => can('marketing:coupon:manage'))

const activeTab = ref('campaigns')

const campaigns = ref<MarketingCampaign[]>([])
const coupons = ref<CouponTemplate[]>([])
const issues = ref<CouponIssue[]>([])

const campaignStatusOptions = ref<DictOption[]>([])
const couponTypeOptions = ref<DictOption[]>([])
const couponStatusOptions = ref<DictOption[]>([])

const loading = reactive({
  campaigns: false,
  coupons: false,
  issues: false,
})

async function loadBase() {
  const dicts = await dictsApi.admin()
  campaignStatusOptions.value = dicts.campaign_status || []
  couponTypeOptions.value = dicts.coupon_type || []
  couponStatusOptions.value = dicts.coupon_status || []
}

async function loadCampaigns() {
  if (!canCampaignManage.value) return
  loading.campaigns = true
  try {
    campaigns.value = await marketingApi.listCampaigns()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载活动失败')
  } finally {
    loading.campaigns = false
  }
}

async function loadCoupons() {
  if (!canCouponManage.value) return
  loading.coupons = true
  try {
    coupons.value = await marketingApi.listCoupons()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载优惠券失败')
  } finally {
    loading.coupons = false
  }
}

async function refreshAll() {
  await loadCampaigns()
  await loadCoupons()
}

const campaignDialogOpen = ref(false)
const couponDialogOpen = ref(false)
const issueDialogOpen = ref(false)

const editingCampaignId = ref<number | null>(null)
const editingCouponId = ref<number | null>(null)

const campaignForm = reactive<CampaignCreate>({
  name: '',
  description: '',
  status: 'draft',
  start_at: null,
  end_at: null,
})

const couponForm = reactive<CouponTemplateCreate>({
  code: '',
  name: '',
  coupon_type: 'amount',
  value: 0,
  min_spend: 0,
  max_discount: null,
  total_limit: null,
  per_user_limit: null,
  start_at: null,
  end_at: null,
  status: 'active',
})

function openCampaignCreate() {
  editingCampaignId.value = null
  campaignForm.name = ''
  campaignForm.description = ''
  campaignForm.status = 'draft'
  campaignForm.start_at = null
  campaignForm.end_at = null
  campaignDialogOpen.value = true
}

function openCampaignEdit(row: MarketingCampaign) {
  editingCampaignId.value = row.id
  campaignForm.name = row.name
  campaignForm.description = row.description || ''
  campaignForm.status = row.status
  campaignForm.start_at = row.start_at
  campaignForm.end_at = row.end_at
  campaignDialogOpen.value = true
}

async function submitCampaign() {
  try {
    if (!campaignForm.name?.trim()) return ElMessage.warning('请输入活动名称')
    if (!editingCampaignId.value) {
      await marketingApi.createCampaign(campaignForm)
      ElMessage.success('活动已创建')
    } else {
      await marketingApi.updateCampaign(editingCampaignId.value, campaignForm)
      ElMessage.success('活动已更新')
    }
    campaignDialogOpen.value = false
    await loadCampaigns()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}

function openCouponCreate() {
  editingCouponId.value = null
  couponForm.code = ''
  couponForm.name = ''
  couponForm.coupon_type = 'amount'
  couponForm.value = 0
  couponForm.min_spend = 0
  couponForm.max_discount = null
  couponForm.total_limit = null
  couponForm.per_user_limit = null
  couponForm.start_at = null
  couponForm.end_at = null
  couponForm.status = 'active'
  couponDialogOpen.value = true
}

function openCouponEdit(row: CouponTemplate) {
  editingCouponId.value = row.id
  couponForm.code = row.code
  couponForm.name = row.name
  couponForm.coupon_type = row.coupon_type
  couponForm.value = row.value
  couponForm.min_spend = row.min_spend
  couponForm.max_discount = row.max_discount
  couponForm.total_limit = row.total_limit
  couponForm.per_user_limit = row.per_user_limit
  couponForm.start_at = row.start_at
  couponForm.end_at = row.end_at
  couponForm.status = row.status
  couponDialogOpen.value = true
}

async function submitCoupon() {
  try {
    if (!couponForm.code?.trim()) return ElMessage.warning('请输入优惠券编码')
    if (!couponForm.name?.trim()) return ElMessage.warning('请输入优惠券名称')
    if (!editingCouponId.value) {
      await marketingApi.createCoupon(couponForm)
      ElMessage.success('优惠券已创建')
    } else {
      await marketingApi.updateCoupon(editingCouponId.value, couponForm)
      ElMessage.success('优惠券已更新')
    }
    couponDialogOpen.value = false
    await loadCoupons()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}

async function openIssues(row: CouponTemplate) {
  issueDialogOpen.value = true
  loading.issues = true
  try {
    issues.value = await marketingApi.listCouponIssues(row.id)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载发放记录失败')
  } finally {
    loading.issues = false
  }
}

function couponTypeLabel(code: string) {
  return couponTypeOptions.value.find((o) => o.value === code)?.label || code
}

function couponStatusLabel(code: string) {
  return couponStatusOptions.value.find((o) => o.value === code)?.label || code
}

function campaignStatusLabel(code: string) {
  return campaignStatusOptions.value.find((o) => o.value === code)?.label || code
}

onMounted(async () => {
  await loadBase()
  await refreshAll()
})
</script>

<template>
  <div class="page">
    <el-card shadow="never" class="card">
      <template #header>
        <div class="header">
          <div class="title">营销中心</div>
          <div class="actions">
            <el-button @click="refreshAll">刷新</el-button>
          </div>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="活动管理" name="campaigns">
          <div class="filter-bar">
            <el-button type="primary" :disabled="!canCampaignManage" @click="openCampaignCreate">新建活动</el-button>
          </div>
          <el-table :data="campaigns" v-loading="loading.campaigns" stripe>
            <el-table-column prop="name" label="活动名称" min-width="180" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">{{ campaignStatusLabel(row.status) }}</template>
            </el-table-column>
            <el-table-column prop="start_at" label="开始时间" min-width="160" />
            <el-table-column prop="end_at" label="结束时间" min-width="160" />
            <el-table-column prop="description" label="说明" min-width="200" show-overflow-tooltip />
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{ row }">
                <el-button link type="primary" :disabled="!canCampaignManage" @click="openCampaignEdit(row)">
                  编辑
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <el-tab-pane label="优惠券管理" name="coupons">
          <div class="filter-bar">
            <el-button type="primary" :disabled="!canCouponManage" @click="openCouponCreate">新建优惠券</el-button>
          </div>
          <el-table :data="coupons" v-loading="loading.coupons" stripe>
            <el-table-column prop="name" label="优惠券名称" min-width="180" />
            <el-table-column prop="code" label="编码" min-width="140" />
            <el-table-column prop="coupon_type" label="类型" width="120">
              <template #default="{ row }">{{ couponTypeLabel(row.coupon_type) }}</template>
            </el-table-column>
            <el-table-column prop="value" label="面值" width="90" />
            <el-table-column prop="min_spend" label="门槛" width="90" />
            <el-table-column prop="issued_count" label="已领" width="80" />
            <el-table-column prop="used_count" label="已用" width="80" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">{{ couponStatusLabel(row.status) }}</template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button link type="primary" :disabled="!canCouponManage" @click="openCouponEdit(row)">编辑</el-button>
                <el-button link type="info" :disabled="!canCouponManage" @click="openIssues(row)">发放记录</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>

  <el-dialog v-model="campaignDialogOpen" :title="editingCampaignId ? '编辑活动' : '新建活动'" width="600px" append-to-body align-center>
    <el-form label-width="90px">
      <el-form-item label="名称">
        <el-input v-model="campaignForm.name" placeholder="活动名称" />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="campaignForm.status" placeholder="选择状态" style="width: 100%">
          <el-option v-for="o in campaignStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="开始时间">
        <el-date-picker v-model="campaignForm.start_at" type="datetime" placeholder="可选" style="width: 100%" />
      </el-form-item>
      <el-form-item label="结束时间">
        <el-date-picker v-model="campaignForm.end_at" type="datetime" placeholder="可选" style="width: 100%" />
      </el-form-item>
      <el-form-item label="说明">
        <el-input v-model="campaignForm.description" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="campaignDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canCampaignManage" @click="submitCampaign">提交</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="couponDialogOpen" :title="editingCouponId ? '编辑优惠券' : '新建优惠券'" width="720px" append-to-body align-center>
    <el-form label-width="100px">
      <el-form-item label="编码">
        <el-input v-model="couponForm.code" :disabled="Boolean(editingCouponId)" placeholder="如：WELCOME10" />
      </el-form-item>
      <el-form-item label="名称">
        <el-input v-model="couponForm.name" placeholder="优惠券名称" />
      </el-form-item>
      <el-form-item label="类型">
        <el-select v-model="couponForm.coupon_type" placeholder="选择类型" style="width: 100%">
          <el-option v-for="o in couponTypeOptions" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
      </el-form-item>
      <el-form-item label="面值">
        <el-input-number v-model="couponForm.value" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="门槛">
        <el-input-number v-model="couponForm.min_spend" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="最高优惠">
        <el-input-number v-model="couponForm.max_discount" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="总量上限">
        <el-input-number v-model="couponForm.total_limit" :min="0" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="单人上限">
        <el-input-number v-model="couponForm.per_user_limit" :min="0" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="有效期">
        <el-date-picker v-model="couponForm.start_at" type="datetime" placeholder="开始时间" style="width: 48%" />
        <el-date-picker v-model="couponForm.end_at" type="datetime" placeholder="结束时间" style="width: 48%; margin-left: 4%" />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="couponForm.status" placeholder="选择状态" style="width: 100%">
          <el-option v-for="o in couponStatusOptions" :key="o.value" :label="o.label" :value="o.value" />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="couponDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canCouponManage" @click="submitCoupon">提交</el-button>
    </template>
  </el-dialog>

  <el-dialog v-model="issueDialogOpen" title="优惠券发放记录" width="720px" append-to-body align-center>
    <el-table :data="issues" v-loading="loading.issues" stripe>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="user_id" label="用户ID" width="100" />
      <el-table-column prop="status" label="状态" width="120" />
      <el-table-column prop="issued_at" label="领取时间" min-width="160" />
      <el-table-column prop="expires_at" label="到期时间" min-width="160" />
    </el-table>
    <template #footer>
      <el-button @click="issueDialogOpen = false">关闭</el-button>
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
.actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.filter-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
</style>
