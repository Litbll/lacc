import { defineStore } from 'pinia'

import { authApi } from '@/api/modules/auth'
import type { AdminAccount, LoginRequest } from '@/api/types'

const TOKEN_KEY = 'lacc_admin_token'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) ?? '',
    account: null as AdminAccount | null,
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
  },
  actions: {
    async login(payload: LoginRequest) {
      this.loading = true
      try {
        const res = await authApi.login(payload)
        this.token = res.access_token
        localStorage.setItem(TOKEN_KEY, this.token)
        this.account = res.account
      } finally {
        this.loading = false
      }
    },
    logout() {
      this.token = ''
      this.account = null
      localStorage.removeItem(TOKEN_KEY)
    },
    async fetchMe() {
      if (!this.token) return
      this.account = await authApi.me()
    },
  },
})

