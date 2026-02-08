import { http } from '@/api/http'
import type { ApiEnvelope, ColdChainAlert } from '@/api/types'

export const alertsApi = {
  async list(params: {
    acknowledged?: boolean
    limit?: number
    offset?: number
  }): Promise<ColdChainAlert[]> {
    const resp = await http.get<ApiEnvelope<ColdChainAlert[]>>('/api/v1/alerts', { params })
    return resp.data.data
  },
  async acknowledge(id: number): Promise<void> {
    await http.post(`/api/v1/alerts/${id}/ack`)
  },
}

