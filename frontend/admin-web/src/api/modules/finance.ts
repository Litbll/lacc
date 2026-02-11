import { http } from '@/api/http'
import type { ApiEnvelope, FinanceEntry, FinanceReconciliation, FinanceSummary } from '@/api/types'

export type FinanceSummaryQuery = {
  start?: string
  end?: string
}

export type FinanceEntryQuery = FinanceSummaryQuery & {
  entry_type?: string
  limit?: number
  offset?: number
}

export type FinanceEntryCreate = {
  entry_type: string
  amount: number
  occurred_at?: string | null
  notes?: string | null
  source_type?: string | null
  source_id?: number | null
}

export type FinanceReconciliationCreate = {
  period_start: string
  period_end: string
  notes?: string | null
}

export type FinanceReconciliationClose = {
  notes?: string | null
}

export const financeApi = {
  async summary(params?: FinanceSummaryQuery): Promise<FinanceSummary> {
    const resp = await http.get<ApiEnvelope<FinanceSummary>>('/api/v1/admin/finance/summary', { params })
    return resp.data.data
  },
  async listEntries(params?: FinanceEntryQuery): Promise<FinanceEntry[]> {
    const resp = await http.get<ApiEnvelope<FinanceEntry[]>>('/api/v1/admin/finance/entries', { params })
    return resp.data.data
  },
  async createEntry(payload: FinanceEntryCreate): Promise<FinanceEntry> {
    const resp = await http.post<ApiEnvelope<FinanceEntry>>('/api/v1/admin/finance/entries', payload)
    return resp.data.data
  },
  async listReconciliations(): Promise<FinanceReconciliation[]> {
    const resp = await http.get<ApiEnvelope<FinanceReconciliation[]>>('/api/v1/admin/finance/reconciliations')
    return resp.data.data
  },
  async createReconciliation(payload: FinanceReconciliationCreate): Promise<FinanceReconciliation> {
    const resp = await http.post<ApiEnvelope<FinanceReconciliation>>('/api/v1/admin/finance/reconciliations', payload)
    return resp.data.data
  },
  async closeReconciliation(id: number, payload: FinanceReconciliationClose): Promise<FinanceReconciliation> {
    const resp = await http.post<ApiEnvelope<FinanceReconciliation>>(
      `/api/v1/admin/finance/reconciliations/${id}/close`,
      payload,
    )
    return resp.data.data
  },
}
