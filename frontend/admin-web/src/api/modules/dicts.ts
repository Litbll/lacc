import { http } from '@/api/http'
import type { ApiEnvelope, AdminDicts } from '@/api/types'

export const dictsApi = {
  async admin(): Promise<AdminDicts> {
    const resp = await http.get<ApiEnvelope<AdminDicts>>('/api/v1/admin/dicts')
    return resp.data.data
  },
}
