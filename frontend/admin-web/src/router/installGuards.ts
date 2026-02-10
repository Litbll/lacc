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
    if (to.name === 'login' && auth.isAuthenticated) {
      return { name: 'dashboard' }
    }
    const permission = to.meta?.permission as string | string[] | undefined
    if (permission && auth.isAuthenticated && !can(permission)) {
      return { name: 'dashboard' }
    }
    return true
  })
}
