<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import * as Icons from '@element-plus/icons-vue'

import { systemApi } from '@/api/modules/system'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()

const loading = ref(false)
const saving = ref(false)
const passwordSaving = ref(false)

const account = computed(() => auth.account)

const profileForm = reactive({
  display_name: '',
})

const passwordForm = reactive({
  current_password: '',
  new_password: '',
  confirm_password: '',
})

function formatTime(value?: string | null) {
  if (!value) return '—'
  const dt = new Date(value)
  if (Number.isNaN(dt.getTime())) return value
  return dt.toLocaleString()
}

async function loadProfile() {
  loading.value = true
  try {
    await auth.fetchMe()
    profileForm.display_name = auth.account?.display_name || ''
  } catch (error) {
    ElMessage.error('加载个人信息失败')
  } finally {
    loading.value = false
  }
}

async function saveProfile() {
  if (!profileForm.display_name.trim()) {
    ElMessage.warning('请输入姓名')
    return
  }
  saving.value = true
  try {
    const updated = await systemApi.updateMe({ display_name: profileForm.display_name.trim() })
    auth.$patch({ account: { ...(auth.account || {}), ...updated } })
    ElMessage.success('资料已更新')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '更新失败')
  } finally {
    saving.value = false
  }
}

async function savePassword() {
  if (!passwordForm.current_password || !passwordForm.new_password) {
    ElMessage.warning('请完整填写密码信息')
    return
  }
  if (passwordForm.new_password.length < 6) {
    ElMessage.warning('新密码至少 6 位')
    return
  }
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  passwordSaving.value = true
  try {
    await systemApi.updateMyPassword({
      current_password: passwordForm.current_password,
      new_password: passwordForm.new_password,
    })
    passwordForm.current_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
    ElMessage.success('密码已更新')
  } catch (error: any) {
    ElMessage.error(error?.response?.data?.detail || '修改密码失败')
  } finally {
    passwordSaving.value = false
  }
}

onMounted(loadProfile)
</script>

<template>
  <div class="page">
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="card" v-loading="loading">
          <template #header>
            <div class="card-title">
              <el-icon><Icons.User /></el-icon>
              <span>个人资料</span>
            </div>
          </template>
          <el-form label-width="90px">
            <el-form-item label="账号">
              <el-input :model-value="account?.username || '—'" disabled />
            </el-form-item>
            <el-form-item label="姓名">
              <el-input v-model="profileForm.display_name" placeholder="请输入姓名" />
            </el-form-item>
            <el-form-item label="角色">
              <div class="tag-list">
                <el-tag v-for="code in account?.role_codes || []" :key="code" size="small">
                  {{ code }}
                </el-tag>
                <el-tag v-if="(account?.role_codes || []).length === 0" size="small" type="info">{{ account?.role || '—' }}</el-tag>
              </div>
            </el-form-item>
            <el-form-item label="最后登录">
              <span>{{ formatTime(account?.last_login_at) }}</span>
            </el-form-item>
            <el-form-item label="创建时间">
              <span>{{ formatTime(account?.created_at) }}</span>
            </el-form-item>
          </el-form>
          <div class="card-actions">
            <el-button type="primary" :loading="saving" @click="saveProfile">保存资料</el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="card">
          <template #header>
            <div class="card-title">
              <el-icon><Icons.Lock /></el-icon>
              <span>修改密码</span>
            </div>
          </template>
          <el-form label-width="90px">
            <el-form-item label="当前密码">
              <el-input v-model="passwordForm.current_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input v-model="passwordForm.new_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="确认密码">
              <el-input v-model="passwordForm.confirm_password" type="password" show-password />
            </el-form-item>
          </el-form>
          <div class="card-actions">
            <el-button type="primary" :loading="passwordSaving" @click="savePassword">更新密码</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped lang="scss">
.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.card-actions {
  display: flex;
  justify-content: flex-end;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
</style>
