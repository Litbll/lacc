import type { Router } from 'vue-router'

import { usePermissions } from '@/composables/usePermissions'
import { useAuthStore } from '@/stores/auth'

export function installGuards(router: Router) {
  router.beforeEach(async (to) => {
    const auth = useAuthStore()
    const { can } = usePermissions()
    const isPublic = Boolean(to.meta.public)

    if (!isPublic && !auth.isAuthenticated) {
      return { name: 'login', query: { redirect: to.fullPath } }
    }
    if (auth.isAuthenticated && !auth.account) {
      try {
        await auth.fetchMe()
      } catch (error) {
        auth.logout()
        return { name: 'login', query: { redirect: to.fullPath } }
      }
    }
    if (to.name === 'login' && auth.isAuthenticated) {
      const fallback = router
        .getRoutes()
        .find((r) => r.path === '/' && (r.children?.length ?? 0) > 0)
        ?.children?.find((r) => {
          if (r.meta?.hidden) return false
          const permission = r.meta?.permission as string | string[] | undefined
          if (!permission) return true
          return can(permission)
        })
      if (fallback?.name) {
        return { name: String(fallback.name) }
      }
      return true
    }
    const permission = to.meta?.permission as string | string[] | undefined
    if (permission && auth.isAuthenticated && !can(permission)) {
      const fallback = router
        .getRoutes()
        .find((r) => r.path === '/' && (r.children?.length ?? 0) > 0)
        ?.children?.find((r) => {
          if (r.meta?.hidden) return false
          const required = r.meta?.permission as string | string[] | undefined
          if (!required) return true
          return can(required)
        })
      if (fallback?.name && fallback.name !== to.name) {
        return { name: String(fallback.name) }
      }
      auth.logout()
      return { name: 'login', query: { redirect: to.fullPath } }
    }
    return true
  })
}
