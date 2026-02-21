<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { dictsApi } from '@/api/modules/dicts'
import { marketingApi, type CampaignCreate, type CouponIssueCreate, type CouponTemplateCreate, type MembershipTierCreate } from '@/api/modules/marketing'
import { systemApi } from '@/api/modules/system'
import type { ConsumerUser, CouponIssue, CouponTemplate, DictOption, MarketingCampaign, MembershipTier } from '@/api/types'
import { usePermissions } from '@/composables/usePermissions'
const { can } = usePermissions()
const canCampaignManage = computed(() => can('marketing:campaign:manage'))
const canCouponManage = computed(() => can('marketing:coupon:manage'))
const activeTab = ref('campaigns')
const campaigns = ref<MarketingCampaign[]>([])
const coupons = ref<CouponTemplate[]>([])
const issues = ref<CouponIssue[]>([])
const tiers = ref<MembershipTier[]>([])
const consumers = ref<ConsumerUser[]>([])
const campaignStatusOptions = ref<DictOption[]>([])
const couponTypeOptions = ref<DictOption[]>([])
const couponStatusOptions = ref<DictOption[]>([])
const loading = reactive({
  campaigns: false,
  coupons: false,
  issues: false,
  tiers: false,
})
async function loadBase() {
  const dicts = await dictsApi.admin()
  campaignStatusOptions.value = dicts.campaign_status || []
  couponTypeOptions.value = dicts.coupon_type || []
  couponStatusOptions.value = dicts.coupon_status || []
}
async function loadConsumers() {
  if (!canCouponManage.value) return
  if (consumers.value.length) return
  try {
    consumers.value = await systemApi.consumers()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载用户失败')
  }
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
async function loadTiers() {
  if (!canCouponManage.value) return
  loading.tiers = true
  try {
    tiers.value = await marketingApi.listMembershipTiers()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载会员等级失败')
  } finally {
    loading.tiers = false
  }
}
async function refreshAll() {
  await loadCampaigns()
  await loadCoupons()
  await loadTiers()
}
const campaignDialogOpen = ref(false)
const couponDialogOpen = ref(false)
const issueDialogOpen = ref(false)
const issueCreateDialogOpen = ref(false)
const tierDialogOpen = ref(false)
const editingCampaignId = ref<number | null>(null)
const editingCouponId = ref<number | null>(null)
const editingTierId = ref<number | null>(null)
const issuingCoupon = ref<CouponTemplate | null>(null)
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
const issueForm = reactive<CouponIssueCreate>({
  user_id: 0,
  expires_at: null,
})
const tierForm = reactive<MembershipTierCreate>({
  code: "",
  name: "",
  level: 1,
  quarter_spend_threshold: 0,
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
function openTierCreate() {
  editingTierId.value = null
  tierForm.code = ''
  tierForm.name = ''
  tierForm.level = 1
  tierForm.quarter_spend_threshold = 0
  tierDialogOpen.value = true
}
function openTierEdit(row: MembershipTier) {
  editingTierId.value = row.id
  tierForm.code = row.code
  tierForm.name = row.name
  tierForm.level = row.level
  tierForm.quarter_spend_threshold = row.quarter_spend_threshold
  tierDialogOpen.value = true
}
async function submitTier() {
  try {
    if (!tierForm.name?.trim()) return ElMessage.warning('请输入会员等级名称')
    if (!editingTierId.value) {
      if (!tierForm.code?.trim()) return ElMessage.warning('请输入会员等级编码')
      await marketingApi.createMembershipTier(tierForm)
      ElMessage.success('会员等级已创建')
    } else {
      await marketingApi.updateMembershipTier(editingTierId.value, {
        name: tierForm.name,
        level: tierForm.level,
        quarter_spend_threshold: tierForm.quarter_spend_threshold,
      })
      ElMessage.success('会员等级已更新')
    }
    tierDialogOpen.value = false
    await loadTiers()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '提交失败')
  }
}
async function deleteTier(row: MembershipTier) {
  try {
    await ElMessageBox.confirm(`确认删除会员等级 ${row.name} 吗？`, '删除确认', {
      type: 'warning',
      confirmButtonText: '确认',
      cancelButtonText: '取消',
    })
    await marketingApi.deleteMembershipTier(row.id)
    ElMessage.success('已删除')
    await loadTiers()
  } catch (e: any) {
    if (e === 'cancel' || e === 'close') return
    ElMessage.error(e?.response?.data?.detail || '删除失败')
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
function openIssueCreate(row: CouponTemplate) {
  issuingCoupon.value = row
  issueForm.user_id = 0
  issueForm.expires_at = null
  issueCreateDialogOpen.value = true
  loadConsumers()
}
async function submitIssue() {
  if (!issuingCoupon.value) return
  if (!issueForm.user_id) {
    ElMessage.warning('请选择发放用户')
    return
  }
  try {
    await marketingApi.issueCoupon(issuingCoupon.value.id, {
      user_id: issueForm.user_id,
      expires_at: issueForm.expires_at || null,
    })
    ElMessage.success('已发放优惠券')
    issueCreateDialogOpen.value = false
    await loadCoupons()
    await openIssues(issuingCoupon.value)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '发放失败')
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
            <el-table-column label="操作" width="120" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" :disabled="!canCampaignManage" @click="openCampaignEdit(row)">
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
            <el-table-column label="操作" width="220" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" :disabled="!canCouponManage" @click="openCouponEdit(row)">编辑</el-button>
                <el-button size="small" type="success" :disabled="!canCouponManage" @click="openIssueCreate(row)">发放</el-button>
                <el-button size="small" type="info" :disabled="!canCouponManage" @click="openIssues(row)">记录</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="会员策略" name="tiers">
          <div class="filter-bar">
            <el-button type="primary" :disabled="!canCouponManage" @click="openTierCreate">新建等级</el-button>
          </div>
          <el-table :data="tiers" v-loading="loading.tiers" stripe>
            <el-table-column prop="code" label="编码" width="140" />
            <el-table-column prop="name" label="等级名称" min-width="160" />
            <el-table-column prop="level" label="等级" width="90" />
            <el-table-column prop="quarter_spend_threshold" label="季度门槛" width="140" />
            <el-table-column label="操作" width="140" fixed="right" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" :disabled="!canCouponManage" @click="openTierEdit(row)">编辑</el-button>
                <el-button size="small" type="danger" :disabled="!canCouponManage" @click="deleteTier(row)">删除</el-button>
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
    <el-dialog v-model="issueCreateDialogOpen" title="发放优惠券" width="520px" append-to-body align-center>
    <el-form label-width="100px">
      <el-form-item label="选择用户">
        <el-select v-model="issueForm.user_id" filterable placeholder="选择用户" style="width: 100%">
          <el-option v-for="u in consumers" :key="u.id" :label="`${u.name}(${u.phone})`" :value="u.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="过期时间">
        <el-date-picker v-model="issueForm.expires_at" type="datetime" placeholder="可选" style="width: 100%" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="issueCreateDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canCouponManage" @click="submitIssue">发放</el-button>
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
  <el-dialog v-model="tierDialogOpen" :title="editingTierId ? '编辑会员等级' : '新建会员等级'" width="600px" append-to-body align-center>
    <el-form label-width="100px">
      <el-form-item label="等级编码">
        <el-input v-model="tierForm.code" :disabled="Boolean(editingTierId)" placeholder="例如: VIP1" />
      </el-form-item>
      <el-form-item label="等级名称">
        <el-input v-model="tierForm.name" placeholder="例如: 白银会员" />
      </el-form-item>
      <el-form-item label="等级数值">
        <el-input-number v-model="tierForm.level" :min="1" controls-position="right" style="width: 100%" />
      </el-form-item>
      <el-form-item label="季度消费金额">
        <el-input-number v-model="tierForm.quarter_spend_threshold" :min="0" :precision="2" controls-position="right" style="width: 100%" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="tierDialogOpen = false">取消</el-button>
      <el-button type="primary" :disabled="!canCouponManage" @click="submitTier">提交</el-button>
    </template>
  </el-dialog>
</template>
<style scoped lang="scss">
.card {
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.6);
  box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.05);
  transition: box-shadow 0.3s ease;
  &:hover {
    box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.08);
  }
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 4px 0;
}
.title {
  font-weight: 800;
  font-size: 18px;
  background: linear-gradient(90deg, #1e293b, #3b82f6);
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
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
  margin-bottom: 16px;
  padding: 12px;
  background: rgba(244, 244, 245, 0.5);
  border-radius: 10px;
}
:deep(.el-table) {
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02);
}
:deep(.el-table th.el-table__cell) {
  background-color: #f8fafc;
  color: #475569;
  font-weight: 700;
}
</style>
