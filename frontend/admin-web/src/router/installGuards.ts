import type { Router } from 'vue-router'
import { usePermissions } from '@/composables/usePermissions'
import { useAuthStore } from '@/stores/auth'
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
      const target = findAccessibleRoute(router, can)
      if (target) {
        return { name: target }
      }
      return { name: 'systemProfile' }
    }
    const permission = to.meta?.permission as string | string[] | undefined
    if (permission && auth.isAuthenticated && !can(permission)) {
      const fallback = findAccessibleRoute(router, can)
      if (fallback && fallback !== to.name) {
        return { name: fallback }
      }
      if (to.name !== 'systemProfile') {
        return { name: 'systemProfile' }
      }
      return true
    }
    return true
  })
}
