import type { Router } from 'vue-router'

import { usePermissions } from '@/composables/usePermissions'
import { useAuthStore } from '@/stores/auth'

/**
 * 找到该用户有权访问的第一个路由（侧边栏菜单项）
 */
function findAccessibleRoute(router: Router, can: (codes: string | string[]) => boolean) {
  const layoutRoute = router
    .getRoutes()
    .find((r) => r.path === '/' && (r.children?.length ?? 0) > 0)
  if (!layoutRoute) return null

  const match = layoutRoute.children?.find((r) => {
    if (r.meta?.hidden) return false
    const permission = r.meta?.permission as string | string[] | undefined
    if (!permission) return true
    return can(permission)
  })
  return match?.name ? String(match.name) : null
}

export function installGuards(router: Router) {
  router.beforeEach(async (to) => {
    const auth = useAuthStore()
    const { can } = usePermissions()
    const isPublic = Boolean(to.meta.public)

    // 1. 未登录 → 去公开页面放行，否则重定向到 login
    if (!isPublic && !auth.isAuthenticated) {
      return { name: 'login', query: { redirect: to.fullPath } }
    }

    // 2. 已有 token 但尚未加载用户信息 → fetchMe
    if (auth.isAuthenticated && !auth.account) {
      try {
        await auth.fetchMe()
      } catch (error) {
        auth.logout()
        return { name: 'login', query: { redirect: to.fullPath } }
      }
    }

    // 3. 已登录用户访问 login 页 → 重定向到有权限的首页
    if (to.name === 'login' && auth.isAuthenticated) {
      const target = findAccessibleRoute(router, can)
      if (target) {
        return { name: target }
      }
      // 如果没有任何可访问菜单，至少让用户进入个人中心
      return { name: 'systemProfile' }
    }

    // 4. 检查目标路由权限
    const permission = to.meta?.permission as string | string[] | undefined
    if (permission && auth.isAuthenticated && !can(permission)) {
      // 没有权限 → 尝试跳转到有权限的页面
      const fallback = findAccessibleRoute(router, can)
      if (fallback && fallback !== to.name) {
        return { name: fallback }
      }
      // 兜底：至少让用户看到个人中心（无权限要求）
      if (to.name !== 'systemProfile') {
        return { name: 'systemProfile' }
      }
      // 已经在 profile 页了，放行
      return true
    }

    return true
  })
}
