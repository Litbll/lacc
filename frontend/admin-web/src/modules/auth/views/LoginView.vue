<script setup lang="ts">
import { reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const form = reactive({
  username: 'admin',
  password: '',
})

async function onSubmit() {
  try {
    await auth.login({ username: form.username.trim(), password: form.password })
    ElMessage.success('登录成功')
    const redirect = (route.query.redirect as string) || '/dashboard'
    await router.replace(redirect)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '登录失败')
  }
}
</script>

<template>
  <div class="page">
    <div class="card">
      <div class="title">低空冷链物流平台 · 管理端</div>
      <el-form :model="form" @submit.prevent="onSubmit">
        <el-form-item label="账号">
          <el-input v-model="form.username" autocomplete="username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="form.password"
            type="password"
            autocomplete="current-password"
            show-password
          />
        </el-form-item>
        <el-button type="primary" :loading="auth.loading" class="btn" @click="onSubmit">
          登录
        </el-button>
      </el-form>
      <div class="hint">默认账号见 `db/schema.mysql.sql`（username=admin / password=123456）。</div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 24px;
  background:
    radial-gradient(1200px 600px at 10% 10%, rgba(99, 102, 241, 0.18), transparent 60%),
    radial-gradient(900px 500px at 90% 20%, rgba(16, 185, 129, 0.16), transparent 60%),
    radial-gradient(900px 500px at 50% 90%, rgba(59, 130, 246, 0.12), transparent 60%),
    #0b1220;
}
.card {
  width: min(420px, 92vw);
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.35);
  border-radius: 16px;
  padding: 20px 20px 16px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.35);
}
.title {
  font-size: 18px;
  font-weight: 800;
  color: #0f172a;
  margin-bottom: 14px;
}
.btn {
  width: 100%;
}
.hint {
  margin-top: 12px;
  font-size: 12px;
  color: #475569;
}
</style>
