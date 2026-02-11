<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi, type AppConfigPayload } from '@/api/modules/system'
import { usePermissions } from '@/composables/usePermissions'

const { can } = usePermissions()
const canManage = computed(() => can('system:rbac:write'))

const loading = ref(false)
const saving = ref(false)
const config = ref<AppConfigPayload | null>(null)

const form = reactive({
  brandTitle: '',
  brandSubtitle: '',
  contactPhone: '',
  membershipTitle: '',
  membershipDesc: '',
  membershipAction: '',
})

function syncFromConfig(payload: AppConfigPayload | null) {
  const cfg = payload || {}
  form.brandTitle = String(cfg?.home?.brand?.title ?? '')
  form.brandSubtitle = String(cfg?.home?.brand?.subtitle ?? '')
  form.contactPhone = String(cfg?.logistics?.contact_phone ?? '')
  form.membershipTitle = String(cfg?.user_center?.membership_banner?.title ?? '')
  form.membershipDesc = String(cfg?.user_center?.membership_banner?.desc ?? '')
  form.membershipAction = String(cfg?.user_center?.membership_banner?.action ?? '')
}

function buildPayload() {
  const next: AppConfigPayload = config.value ? JSON.parse(JSON.stringify(config.value)) : {}
  next.home = next.home || {}
  next.home.brand = next.home.brand || {}
  next.logistics = next.logistics || {}
  next.user_center = next.user_center || {}
  next.user_center.membership_banner = next.user_center.membership_banner || {}

  next.home.brand.title = form.brandTitle.trim()
  next.home.brand.subtitle = form.brandSubtitle.trim()
  next.logistics.contact_phone = form.contactPhone.trim()
  next.user_center.membership_banner.title = form.membershipTitle.trim()
  next.user_center.membership_banner.desc = form.membershipDesc.trim()
  next.user_center.membership_banner.action = form.membershipAction.trim()

  return next
}

async function loadConfig() {
  loading.value = true
  try {
    const payload = await systemApi.getAdminConfig()
    config.value = payload
    syncFromConfig(payload)
  } catch (error) {
    ElMessage.error('加载系统设置失败')
  } finally {
    loading.value = false
  }
}

async function saveConfig() {
  if (!canManage.value) {
    ElMessage.warning('当前账号没有系统设置权限')
    return
  }
  saving.value = true
  try {
    const payload = buildPayload()
    const updated = await systemApi.updateAdminConfig(payload)
    config.value = updated
    syncFromConfig(updated)
    ElMessage.success('设置已保存')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(loadConfig)
</script>

<template>
  <div class="page">
    <el-card shadow="never" v-loading="loading">
      <template #header>
        <div class="card-title">
          <el-icon><Icons.Setting /></el-icon>
          <span>系统设置</span>
        </div>
      </template>

      <el-form label-width="120px" class="form">
        <el-divider content-position="left">品牌信息</el-divider>
        <el-form-item label="品牌名称">
          <el-input v-model="form.brandTitle" placeholder="例如：LACC" :disabled="!canManage" />
        </el-form-item>
        <el-form-item label="品牌副标题">
          <el-input v-model="form.brandSubtitle" placeholder="例如：同城低空冷链直达" :disabled="!canManage" />
        </el-form-item>

        <el-divider content-position="left">联系信息</el-divider>
        <el-form-item label="客服热线">
          <el-input v-model="form.contactPhone" placeholder="例如：400-888-8888" :disabled="!canManage" />
        </el-form-item>

        <el-divider content-position="left">会员横幅</el-divider>
        <el-form-item label="横幅标题">
          <el-input v-model="form.membershipTitle" placeholder="例如：会员专享权益" :disabled="!canManage" />
        </el-form-item>
        <el-form-item label="横幅描述">
          <el-input v-model="form.membershipDesc" placeholder="例如：解锁无人机免费配送" :disabled="!canManage" />
        </el-form-item>
        <el-form-item label="按钮文案">
          <el-input v-model="form.membershipAction" placeholder="例如：立即开通" :disabled="!canManage" />
        </el-form-item>
      </el-form>

      <div class="actions">
        <el-button :icon="Icons.Refresh" @click="loadConfig">刷新</el-button>
        <el-button type="primary" :loading="saving" :disabled="!canManage" @click="saveConfig">保存设置</el-button>
      </div>

      <div class="hint">
        保存后请刷新小程序端或重新拉取配置。
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.form :deep(.el-divider__text) {
  font-size: 13px;
  color: var(--text-muted);
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 12px;
}

.hint {
  margin-top: 12px;
  font-size: 12px;
  color: var(--text-muted);
}
</style>
