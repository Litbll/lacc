import { http } from '@/api/http'
import type { ApiEnvelope, ProductCategory } from '@/api/types'

export type ProductCategoryCreate = {
  code: string
  name: string
  description?: string | null
  is_active?: boolean
  sort_order?: number
}

export type ProductCategoryUpdate = Partial<ProductCategoryCreate>

export const productCategoriesApi = {
  async list(params?: { active_only?: boolean }): Promise<ProductCategory[]> {
    const resp = await http.get<ApiEnvelope<ProductCategory[]>>('/api/v1/product-categories/list', { params })
    return resp.data.data
  },
  async create(payload: ProductCategoryCreate): Promise<ProductCategory> {
    const resp = await http.post<ApiEnvelope<ProductCategory>>('/api/v1/product-categories/create', payload)
    return resp.data.data
  },
  async update(id: number, payload: ProductCategoryUpdate): Promise<ProductCategory> {
    const resp = await http.patch<ApiEnvelope<ProductCategory>>(`/api/v1/product-categories/${id}`, payload)
    return resp.data.data
  },
  async remove(id: number): Promise<void> {
    await http.delete(`/api/v1/product-categories/${id}`)
  },
}
