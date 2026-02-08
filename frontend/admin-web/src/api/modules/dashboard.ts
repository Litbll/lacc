import { http } from '@/api/http'
import type { ApiEnvelope, DashboardMetrics } from '@/api/types'

export const dashboardApi = {
  async metrics(): Promise<DashboardMetrics> {
    const resp = await http.get<ApiEnvelope<DashboardMetrics>>('/api/v1/admin/metrics')
    return resp.data.data
  },
}

