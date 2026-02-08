import { http } from '@/api/http'
import type { ApiEnvelope, Product } from '@/api/types'

export type ProductCreate = {
  name: string
  category: string
  price: number
  stock: number
  cold_chain_type: string
  description: string
  image_url: string | null
}

export type ProductUpdate = Partial<ProductCreate>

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
  async create(payload: ProductCreate): Promise<Product> {
    const resp = await http.post<ApiEnvelope<Product>>('/api/v1/products/create', payload)
    return resp.data.data
  },
  async update(id: number, payload: ProductUpdate): Promise<Product> {
    const resp = await http.patch<ApiEnvelope<Product>>(`/api/v1/products/${id}`, payload)
    return resp.data.data
  },
  async remove(id: number): Promise<void> {
    await http.delete(`/api/v1/products/${id}`)
  },
  async importItems(items: ProductCreate[]): Promise<{ inserted: number }> {
    const resp = await http.post<ApiEnvelope<{ inserted: number }>>('/api/v1/products/import', { items })
    return resp.data.data
  },
}
