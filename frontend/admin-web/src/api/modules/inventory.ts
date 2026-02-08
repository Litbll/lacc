import { http } from '@/api/http'
import type { ApiEnvelope, DeliveryPointInventoryRow, InventoryFlow } from '@/api/types'

export type InventoryAdjustRequest = {
  delivery_point_id: number
  product_id: number
  type: 'in' | 'out' | 'adjust'
  quantity: number
  remarks?: string
}

export type ProductInventorySummary = {
  product: { id: number; name: string }
  total_on_hand: number
  total_reserved: number
  by_delivery_point: Array<{
    delivery_point_id: number
    delivery_point_name: string
    on_hand: number
    reserved: number
  }>
}

export const inventoryApi = {
  async listPointInventory(delivery_point_id: number): Promise<DeliveryPointInventoryRow[]> {
    const resp = await http.get<ApiEnvelope<DeliveryPointInventoryRow[]>>(`/api/v1/inventory/point/${delivery_point_id}`)
    return resp.data.data
  },
  async listFlows(params?: {
    delivery_point_id?: number
    product_id?: number
    limit?: number
    offset?: number
  }): Promise<InventoryFlow[]> {
    const resp = await http.get<ApiEnvelope<InventoryFlow[]>>('/api/v1/inventory/flows', { params })
    return resp.data.data
  },
  async adjust(payload: InventoryAdjustRequest): Promise<unknown> {
    const resp = await http.post<ApiEnvelope<unknown>>('/api/v1/inventory/adjust', payload)
    return resp.data.data
  },
  async getProduct(product_id: number): Promise<ProductInventorySummary> {
    const resp = await http.get<ApiEnvelope<ProductInventorySummary>>(`/api/v1/inventory/${product_id}`)
    return resp.data.data
  },
}

