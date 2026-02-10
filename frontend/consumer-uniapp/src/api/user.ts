import { get } from '@/utils/request';

export interface UserSummary {
  balance: number;
  coupons: number;
  points: number;
  order_counts: Record<string, number>;
  total_orders?: number;
}

export function getUserSummary(): Promise<UserSummary> {
  return get<UserSummary>('/users/me/summary', undefined, true);
}
