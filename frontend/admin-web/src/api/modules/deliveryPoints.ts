import { http } from '@/api/http'
import type { ApiEnvelope, DeliveryPoint } from '@/api/types'

export type DeliveryPointCreate = Omit<
  DeliveryPoint,
  'id' | 'created_at' | 'updated_at'
>

export type DeliveryPointUpdate = Partial<
  Omit<DeliveryPointCreate, never>
>

export const deliveryPointsApi = {
  async list(params?: { status?: string; limit?: number; offset?: number }): Promise<DeliveryPoint[]> {
    const resp = await http.get<ApiEnvelope<DeliveryPoint[]>>('/api/v1/delivery-points/list', { params })
    return resp.data.data
  },
  async get(id: number): Promise<DeliveryPoint> {
    const resp = await http.get<ApiEnvelope<DeliveryPoint>>(`/api/v1/delivery-points/${id}`)
    return resp.data.data
  },
  async create(payload: DeliveryPointCreate): Promise<DeliveryPoint> {
    const resp = await http.post<ApiEnvelope<DeliveryPoint>>('/api/v1/delivery-points/create', payload)
    return resp.data.data
  },
  async update(id: number, payload: DeliveryPointUpdate): Promise<DeliveryPoint> {
    const resp = await http.patch<ApiEnvelope<DeliveryPoint>>(`/api/v1/delivery-points/${id}`, payload)
    return resp.data.data
  },
}

