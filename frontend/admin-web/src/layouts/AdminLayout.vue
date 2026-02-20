<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as Icons from '@element-plus/icons-vue'

import { usePermissions } from '@/composables/usePermissions'
import { useAuthStore } from '@/stores/auth'
import ErrorBoundary from '@/components/ErrorBoundary.vue'

const auth = useAuthStore()
const { can } = usePermissions()
const route = useRoute()
const router = useRouter()

const isCollapsed = ref(false)

onMounted(async () => {
  await auth.fetchMe()
})

const menuRoutes = computed(() => {
  const root = router
    .getRoutes()
    .find((r) => r.path === '/' && (r.children?.length ?? 0) > 0)
  const children = root?.children ?? []
  return children.filter((r) => {
    if (r.meta?.hidden) return false
    const permission = r.meta?.permission
    if (!permission) return true
    return can(permission as string | string[])
  })
})

function resolveIcon(name?: unknown) {
  if (!name || typeof name !== 'string') return null
  return (Icons as Record<string, unknown>)[name] ?? null
}

function handleLogout() {
  auth.logout()
  router.replace({ name: 'login' })
}
</script>

<template>
  <div class="layout">
    
    <aside class="sider glass" :class="{ collapsed: isCollapsed }">
      <div class="brand">
        <div class="brand__logo-img">
          <img src="/logo.png" alt="Logo" class="logo-image" />
        </div>
        <div class="brand__title" v-show="!isCollapsed">LACC ADMIN</div>
      </div>
      
      <el-scrollbar class="sider__scroll">
        <el-menu
          :default-active="String(route.name ?? '')"
          :collapse="isCollapsed"
          router
          class="menu"
        >
          <el-menu-item
            v-for="r in menuRoutes"
            :key="String(r.name)"
            :index="String(r.name)"
            :route="{ name: r.name }"
          >
            <el-icon v-if="resolveIcon(r.meta?.icon)">
              <component :is="resolveIcon(r.meta?.icon)" />
            </el-icon>
            <template #title>
              <span class="menu-item-title">{{ r.meta?.title ?? r.name }}</span>
            </template>
          </el-menu-item>
        </el-menu>
      </el-scrollbar>

      <div class="sider__footer" v-show="!isCollapsed">
        <div class="version">v1.2.0-Alpha</div>
      </div>
    </aside>

    
    <main class="main">
      <header class="topbar glass">
        <div class="topbar__left">
          <div class="toggle-btn" @click="isCollapsed = !isCollapsed">
            <el-icon :size="20">
              <component :is="isCollapsed ? Icons.Expand : Icons.Fold" />
            </el-icon>
          </div>
          <div class="breadcrumb">
            <span class="breadcrumb__parent">平台</span>
            <el-icon :size="12"><Icons.ArrowRight /></el-icon>
            <span class="breadcrumb__current">{{ route.meta?.title ?? route.name }}</span>
          </div>
        </div>
        
        <div class="topbar__right">
          <div class="topbar__actions">
            <el-badge is-dot class="action-item">
              <el-icon :size="18"><Icons.Bell /></el-icon>
            </el-badge>
          </div>
          <el-dropdown trigger="click">
            <div class="account-btn">
              <el-avatar :size="32" src="https://api.dicebear.com/7.x/avataaars/svg?seed=Felix" />
              <span class="account-name" v-show="!isCollapsed">
                {{ auth.account?.display_name || auth.account?.username || 'Admin' }}
              </span>
              <el-icon><Icons.ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu class="premium-dropdown">
                <el-dropdown-item :icon="Icons.User" @click="router.push({ name: 'systemProfile' })">个人中心</el-dropdown-item>
                <el-dropdown-item :icon="Icons.Setting" @click="router.push({ name: 'systemSettings' })">系统设置</el-dropdown-item>
                <el-dropdown-item divided :icon="Icons.SwitchButton" @click="handleLogout" class="logout-item">
                  退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>
      
      <section class="content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <div class="route-container" :key="String(route.fullPath)">
              <ErrorBoundary>
                <component :is="Component" />
              </ErrorBoundary>
            </div>
          </transition>
        </router-view>
      </section>
    </main>
  </div>
</template>

<style scoped lang="scss">
.layout {
  display: flex;
  height: 100vh;
  background-color: var(--app-bg);
  overflow: hidden;
}

.route-container {
  min-height: 100%;
}

.sider {
  width: 260px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  background: 
    linear-gradient(180deg, rgba(15, 23, 42, 0.95) 0%, rgba(30, 41, 59, 0.9) 100%) !important;
  color: #f8fafc;
  border-right: 1px solid rgba(255, 255, 255, 0.05);
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  z-index: 100;

  &.collapsed {
    width: 72px;
  }
}

.brand {
  height: 64px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  
  &__logo-img {
    width: 48px;
    height: 48px;
    display: grid;
    place-items: center;
    overflow: hidden;
    margin-right: -4px;

    .logo-image {
      width: 100%;
      height: 100%;
      object-fit: contain;
      /* Blend white background with the dark sidebar */
      mix-blend-mode: screen; 
      filter: brightness(1.2) contrast(1.1);
    }
  }

  &__title {
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 1px;
    background: linear-gradient(90deg, #fff, #94a3b8);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    white-space: nowrap;
  }
}

.sider__scroll {
  flex: 1;
}

.menu {
  border-right: none;
  background: transparent;
  padding: 0 8px 12px;
  
  --el-menu-bg-color: transparent;
  --el-menu-text-color: #94a3b8;
  --el-menu-active-color: #fff;
  --el-menu-hover-bg-color: rgba(255, 255, 255, 0.05);
  --el-menu-item-height: 50px;

  :deep(.el-menu-item) {
    border-radius: 10px;
    margin-bottom: 4px;
    
    transition: all 0.3s ease;
    
    &.is-active {
      background: linear-gradient(90deg, var(--primary) 0%, rgba(99, 102, 241, 0.4) 100%);
      box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    }
    
    &:hover:not(.is-active) {
      color: #f8fafc;
    }

    .el-icon {
      font-size: 18px;
      margin-right: 12px;
    }
  }
}

.sider__footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
  
  .version {
    font-size: 11px;
    color: #475569;
    font-family: monospace;
  }
}

.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  position: relative;
}

.topbar {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  z-index: 90;
  border-bottom: 1px solid var(--app-border);
  box-shadow: var(--shadow-sm);
}

.topbar__left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.toggle-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  cursor: pointer;
  color: var(--text-muted);
  transition: all 0.2s ease;
  
  &:hover {
    background: rgba(15, 23, 42, 0.04);
    color: var(--text-main);
  }
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 500;
  
  &__parent {
    color: var(--text-muted);
  }
  
  &__current {
    color: var(--text-main);
    font-weight: 700;
  }
}

.topbar__right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.topbar__actions {
  display: flex;
  gap: 12px;
  color: var(--text-muted);
  
  .action-item {
    cursor: pointer;
    &:hover { color: var(--primary); }
  }
}

.account-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 8px;
  padding-right: 4px;
  border-radius: 12px;
  cursor: pointer;
  transition: background 0.2s ease;
  
  &:hover {
    background: rgba(15, 23, 42, 0.04);
  }
  
  .account-name {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-main);
  }
}

.content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
  overflow-x: hidden;
  background: transparent;
}


.logout-item {
  color: var(--danger) !important;
  &:hover { background-color: #fff1f2 !important; }
}
</style>
