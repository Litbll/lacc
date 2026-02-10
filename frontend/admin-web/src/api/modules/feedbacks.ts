import { http } from '@/api/http'
import type { ApiEnvelope, FeedbackItem } from '@/api/types'

export const feedbacksApi = {
  async list(params?: {
    product_id?: number
    user_id?: number
    rating?: number
    is_public?: boolean
    limit?: number
    offset?: number
  }): Promise<FeedbackItem[]> {
    const resp = await http.get<ApiEnvelope<FeedbackItem[]>>('/api/v1/admin/feedback', { params })
    return resp.data.data
  },
}
