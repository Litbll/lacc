import { http } from '@/api/http'
import type { ApiEnvelope, CouponIssue, CouponTemplate, MarketingCampaign, MembershipTier } from '@/api/types'

export type CampaignCreate = {
  name: string
  description?: string | null
  status?: string
  start_at?: string | null
  end_at?: string | null
}

export type CampaignUpdate = CampaignCreate

export type CouponTemplateCreate = {
  code: string
  name: string
  coupon_type: string
  value: number
  min_spend?: number
  max_discount?: number | null
  total_limit?: number | null
  per_user_limit?: number | null
  start_at?: string | null
  end_at?: string | null
  status?: string
}

export type CouponTemplateUpdate = Omit<CouponTemplateCreate, 'code'>

export type CouponIssueCreate = {
  user_id: number
  expires_at?: string | null
}

export type MembershipTierCreate = {
  code: string
  name: string
  level: number
  quarter_spend_threshold: number
}

export type MembershipTierUpdate = Omit<MembershipTierCreate, 'code'>

export const marketingApi = {
  async listCampaigns(): Promise<MarketingCampaign[]> {
    const resp = await http.get<ApiEnvelope<MarketingCampaign[]>>('/api/v1/admin/marketing/campaigns')
    return resp.data.data
  },
  async createCampaign(payload: CampaignCreate): Promise<MarketingCampaign> {
    const resp = await http.post<ApiEnvelope<MarketingCampaign>>('/api/v1/admin/marketing/campaigns', payload)
    return resp.data.data
  },
  async updateCampaign(id: number, payload: CampaignUpdate): Promise<MarketingCampaign> {
    const resp = await http.patch<ApiEnvelope<MarketingCampaign>>(`/api/v1/admin/marketing/campaigns/${id}`, payload)
    return resp.data.data
  },
  async listCoupons(): Promise<CouponTemplate[]> {
    const resp = await http.get<ApiEnvelope<CouponTemplate[]>>('/api/v1/admin/marketing/coupons')
    return resp.data.data
  },
  async createCoupon(payload: CouponTemplateCreate): Promise<CouponTemplate> {
    const resp = await http.post<ApiEnvelope<CouponTemplate>>('/api/v1/admin/marketing/coupons', payload)
    return resp.data.data
  },
  async updateCoupon(id: number, payload: CouponTemplateUpdate): Promise<CouponTemplate> {
    const resp = await http.patch<ApiEnvelope<CouponTemplate>>(`/api/v1/admin/marketing/coupons/${id}`, payload)
    return resp.data.data
  },
  async listCouponIssues(templateId: number): Promise<CouponIssue[]> {
    const resp = await http.get<ApiEnvelope<CouponIssue[]>>(`/api/v1/admin/marketing/coupons/${templateId}/issues`)
    return resp.data.data
  },
  async issueCoupon(templateId: number, payload: CouponIssueCreate): Promise<CouponIssue> {
    const resp = await http.post<ApiEnvelope<CouponIssue>>(`/api/v1/admin/marketing/coupons/${templateId}/issues`, payload)
    return resp.data.data
  },
  async listMembershipTiers(): Promise<MembershipTier[]> {
    const resp = await http.get<ApiEnvelope<MembershipTier[]>>('/api/v1/admin/memberships/tiers')
    return resp.data.data
  },
  async createMembershipTier(payload: MembershipTierCreate): Promise<MembershipTier> {
    const resp = await http.post<ApiEnvelope<MembershipTier>>('/api/v1/admin/memberships/tiers', payload)
    return resp.data.data
  },
  async updateMembershipTier(id: number, payload: MembershipTierUpdate): Promise<MembershipTier> {
    const resp = await http.patch<ApiEnvelope<MembershipTier>>(`/api/v1/admin/memberships/tiers/${id}`, payload)
    return resp.data.data
  },
  async deleteMembershipTier(id: number): Promise<void> {
    await http.delete(`/api/v1/admin/memberships/tiers/${id}`)
  },
}
