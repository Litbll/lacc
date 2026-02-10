import { computed } from 'vue'

import { useAuthStore } from '@/stores/auth'

export function usePermissions() {
  const auth = useAuthStore()

  const permissions = computed(() => new Set(auth.account?.permissions ?? []))
  const roleCodes = computed(() => new Set(auth.account?.role_codes ?? []))

  const isSuper = computed(() => {
    const account = auth.account
    if (!account) return false
    if (account.role === 'admin') return true
    if (permissions.value.has('*')) return true
    return roleCodes.value.has('super_admin')
  })

  const can = (codes: string | string[]) => {
    if (isSuper.value) return true
    if (Array.isArray(codes)) {
      return codes.some((code) => permissions.value.has(code))
    }
    return permissions.value.has(codes)
  }

  return { isSuper, can }
}
