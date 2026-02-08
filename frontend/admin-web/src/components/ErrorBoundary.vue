<script setup lang="ts">
import { onErrorCaptured, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import * as Icons from '@element-plus/icons-vue'

const route = useRoute()

const hasError = ref(false)
const errorMessage = ref('')

function reset() {
  hasError.value = false
  errorMessage.value = ''
}

function reloadPage() {
  window.location.reload()
}

watch(
  () => route.fullPath,
  () => reset(),
)

onErrorCaptured((err) => {
  hasError.value = true
  errorMessage.value = err instanceof Error ? err.message : String(err)
  console.error('[ErrorBoundary] captured error:', err)
  return false
})
</script>

<template>
  <div class="error-boundary-root">
    <div v-if="hasError" class="error-boundary">
      <el-card class="error-card" shadow="never">
        <div class="error-title">
          <el-icon :size="18"><Icons.WarningFilled /></el-icon>
          <span>页面渲染失败</span>
        </div>
        <div class="error-desc">通常是前端运行时异常或动态模块加载失败导致。</div>
        <div class="error-msg" v-if="errorMessage">{{ errorMessage }}</div>
        <div class="error-actions">
          <el-button :icon="Icons.Refresh" type="primary" @click="reloadPage">刷新页面</el-button>
          <el-button :icon="Icons.Close" @click="reset">忽略并重试</el-button>
        </div>
      </el-card>
    </div>

    <div v-else class="error-ok">
      <slot />
    </div>
  </div>
</template>

<style scoped lang="scss">
.error-boundary-root {
  min-height: 100%;
}
.error-ok {
  min-height: 100%;
}
.error-boundary {
  padding: 24px;
}
.error-card {
  border-radius: 14px;
  max-width: 920px;
}
.error-title {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-weight: 900;
  font-size: 16px;
  color: var(--text-main);
}
.error-desc {
  margin-top: 10px;
  color: rgba(15, 23, 42, 0.7);
  font-size: 13px;
}
.error-msg {
  margin-top: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  background: rgba(15, 23, 42, 0.06);
  color: rgba(15, 23, 42, 0.9);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.6;
  word-break: break-word;
}
.error-actions {
  display: flex;
  gap: 10px;
  margin-top: 14px;
}
</style>
