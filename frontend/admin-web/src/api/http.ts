import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '',
  timeout: 20_000,
})
http.interceptors.request.use((config) => {
  const auth = useAuthStore()
  if (auth.token) {
    config.headers = config.headers ?? {}
    config.headers.Authorization = `Bearer ${auth.token}`
  }
  return config
})
http.interceptors.response.use(
  (resp) => resp,
  async (error) => {
    const config = error.config as any
    if (config) {
      config.__retryCount = config.__retryCount || 0
      const status = error?.response?.status
      const shouldRetry = !error.response || (status >= 500 && status < 600)

      if (shouldRetry && config.__retryCount < 2) {
        config.__retryCount += 1
        const delay = 1000 * config.__retryCount
        await new Promise((resolve) => setTimeout(resolve, delay))
        return http(config)
      }
    }

    const status = error?.response?.status
    if (status === 401) {
      const auth = useAuthStore()
      auth.logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)
