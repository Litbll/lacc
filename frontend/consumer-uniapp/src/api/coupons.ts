import { get, post } from '@/utils/request';

export interface CouponTemplate {
  id: number;
  code: string;
  name: string;
  coupon_type: string;
  value: number;
  min_spend: number;
  max_discount?: number | null;
  total_limit?: number | null;
  per_user_limit?: number | null;
  issued_count?: number;
  used_count?: number;
  status?: string;
  start_at?: string | null;
  end_at?: string | null;
  claimed_count?: number;
}

export interface CouponIssue {
  id: number;
  template_id: number;
  status: string;
  issued_at: string;
  expires_at?: string | null;
  name: string;
  coupon_type: string;
  value: number;
  min_spend: number;
}

export function getAvailableCoupons(): Promise<CouponTemplate[]> {
  return get<CouponTemplate[]>('/coupons/available', undefined, true);
}

export function getMyCoupons(status?: string): Promise<CouponIssue[]> {
  return get<CouponIssue[]>('/coupons/me', status ? { status } : undefined, true);
}

export function getMyCouponSummary(): Promise<Record<string, number>> {
  return get<Record<string, number>>('/coupons/me/summary', undefined, true);
}

export function claimCoupon(templateId: number): Promise<{ issue_id: number }> {
  return post<{ issue_id: number }>(`/coupons/${templateId}/claim`, {}, true);
}
