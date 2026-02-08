import { http } from '@/api/http'
import type { ApiEnvelope, Product } from '@/api/types'

export const productsApi = {
  async list(params: {
    category?: string
    search?: string
    sort?: string
    limit?: number
    offset?: number
  }): Promise<Product[]> {
    const resp = await http.get<ApiEnvelope<Product[]>>('/api/v1/products/list', { params })
    return resp.data.data
  },
}

