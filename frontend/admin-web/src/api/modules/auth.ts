import { http } from '@/api/http'
import type { AdminAccount, ApiEnvelope, LoginRequest, LoginResponse } from '@/api/types'

export const authApi = {
  async login(payload: LoginRequest): Promise<LoginResponse> {
    const resp = await http.post<LoginResponse>('/api/v1/auth/login', payload)
    return resp.data
  },
  async me(): Promise<AdminAccount> {
    const resp = await http.get<ApiEnvelope<AdminAccount>>('/api/v1/auth/me')
    return resp.data.data
  },
}

