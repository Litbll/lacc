import { http } from '@/api/http'
import type { ApiEnvelope, Payment } from '@/api/types'

export const paymentsApi = {
  async getByOrder(orderId: number): Promise<Payment | null> {
    const resp = await http.get<ApiEnvelope<Payment | null>>(`/api/v1/payments/order/${orderId}`)
    return resp.data.data
  },
  async initiate(orderId: number, method: string, idempotencyKey?: string): Promise<Payment> {
    const resp = await http.post<ApiEnvelope<Payment>>('/api/v1/payments/initiate', {
      order_id: orderId,
      method,
      idempotency_key: idempotencyKey,
    })
    return resp.data.data
  },
  async confirm(paymentId: number): Promise<Payment> {
    const resp = await http.post<ApiEnvelope<Payment>>(`/api/v1/payments/${paymentId}/confirm`)
    return resp.data.data
  },
  async refund(paymentId: number): Promise<Payment> {
    const resp = await http.post<ApiEnvelope<Payment>>(`/api/v1/payments/${paymentId}/refund`)
    return resp.data.data
  },
}
