import { http } from '@/api/http'
import type {
  ApiEnvelope,
  DeliveryPointOption,
  EmployeeOption,
  ProcurementAlert,
  ProcurementCategoryOption,
  ProcurementCategoryRule,
  ProcurementOrder,
  ProcurementReceipt,
  ProcurementRequest,
} from '@/api/types'

export type CategoryRuleUpdate = { threshold: number; manager_id?: number | null }
export type CategoryStaffUpdate = { admin_ids: number[] }
export type AlertToRequest = { quantity: number; remark?: string }
export type ProcurementRequestCreate = {
  category_code: string
  items: Array<{ product_id: number; quantity: number }>
  remark?: string
}
export type ReceiptCreate = {
  delivery_point_id?: number | null
  items: Array<{ product_id: number; actual_qty: number }>
}

export const procurementApi = {
  async listStaffOptions(): Promise<EmployeeOption[]> {
    const resp = await http.get<ApiEnvelope<EmployeeOption[]>>('/api/v1/admin/procurement/staff-options')
    return resp.data.data
  },
  async listDeliveryPoints(): Promise<DeliveryPointOption[]> {
    const resp = await http.get<ApiEnvelope<DeliveryPointOption[]>>('/api/v1/admin/procurement/delivery-points')
    return resp.data.data
  },
  async listCategoryOptions(): Promise<ProcurementCategoryOption[]> {
    const resp = await http.get<ApiEnvelope<ProcurementCategoryOption[]>>('/api/v1/admin/procurement/categories/options')
    return resp.data.data
  },
  async listCategoryRules(): Promise<ProcurementCategoryRule[]> {
    const resp = await http.get<ApiEnvelope<ProcurementCategoryRule[]>>('/api/v1/admin/procurement/categories')
    return resp.data.data
  },
  async updateCategoryRule(categoryCode: string, payload: CategoryRuleUpdate): Promise<void> {
    await http.put<ApiEnvelope<any>>(`/api/v1/admin/procurement/categories/${categoryCode}`, payload)
  },
  async updateCategoryStaff(categoryCode: string, payload: CategoryStaffUpdate): Promise<void> {
    await http.put<ApiEnvelope<any>>(`/api/v1/admin/procurement/categories/${categoryCode}/staff`, payload)
  },
  async listAlerts(status?: string): Promise<ProcurementAlert[]> {
    const resp = await http.get<ApiEnvelope<ProcurementAlert[]>>('/api/v1/admin/procurement/alerts', {
      params: { status },
    })
    return resp.data.data
  },
  async acknowledgeAlert(alertId: number): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/alerts/${alertId}/ack`)
  },
  async requestFromAlert(alertId: number, payload: AlertToRequest): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/alerts/${alertId}/request`, payload)
  },
  async listRequests(status?: string): Promise<ProcurementRequest[]> {
    const resp = await http.get<ApiEnvelope<ProcurementRequest[]>>('/api/v1/admin/procurement/requests', {
      params: { status },
    })
    return resp.data.data
  },
  async createRequest(payload: ProcurementRequestCreate): Promise<void> {
    await http.post<ApiEnvelope<any>>('/api/v1/admin/procurement/requests', payload)
  },
  async approveRequest(requestId: number): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/requests/${requestId}/approve`)
  },
  async rejectRequest(requestId: number): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/requests/${requestId}/reject`)
  },
  async listOrders(status?: string): Promise<ProcurementOrder[]> {
    const resp = await http.get<ApiEnvelope<ProcurementOrder[]>>('/api/v1/admin/procurement/orders', {
      params: { status },
    })
    return resp.data.data
  },
  async approveOrder(orderId: number): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/orders/${orderId}/approve`)
  },
  async markOrdered(orderId: number): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/orders/${orderId}/mark-ordered`)
  },
  async createReceipt(orderId: number, payload: ReceiptCreate): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/orders/${orderId}/receipts`, payload)
  },
  async listReceipts(status?: string): Promise<ProcurementReceipt[]> {
    const resp = await http.get<ApiEnvelope<ProcurementReceipt[]>>('/api/v1/admin/procurement/receipts', {
      params: { status },
    })
    return resp.data.data
  },
  async verifyReceipt(receiptId: number, approved: boolean): Promise<void> {
    await http.post<ApiEnvelope<any>>(`/api/v1/admin/procurement/receipts/${receiptId}/verify`, { approved })
  },
}
