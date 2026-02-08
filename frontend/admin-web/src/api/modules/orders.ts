import { http } from '@/api/http'
import type { ApiEnvelope, Order, OrderDetail } from '@/api/types'

export const ordersApi = {
  async list(params: { status?: string; limit?: number; offset?: number }): Promise<Order[]> {
    const resp = await http.get<ApiEnvelope<Order[]>>('/api/v1/orders', { params })
    return resp.data.data
  },
  async get(id: number): Promise<OrderDetail> {
    const resp = await http.get<ApiEnvelope<OrderDetail>>(`/api/v1/orders/${id}`)
    return resp.data.data
  },
  async dispatch(id: number, delivery_point_id?: number): Promise<void> {
    if (delivery_point_id != null) {
      await http.post(`/api/v1/orders/${id}/dispatch`, { delivery_point_id })
      return
    }
    await http.post(`/api/v1/orders/${id}/dispatch`)
  },
  async updateStatus(id: number, status: string): Promise<void> {
    await http.post(`/api/v1/orders/${id}/status`, { status })
  },
  async getTracking(id: number): Promise<unknown> {
    const resp = await http.get<ApiEnvelope<unknown>>(`/api/v1/orders/${id}/tracking`)
    return resp.data.data
  },
}
