import { get } from '@/utils/request';

export interface Membership {
  id: number;
  user_id: number;
  tier: 'platinum' | 'gold' | 'silver' | 'bronze';
  points: number;
  annual_spend: number;
  created_at?: string;
  updated_at?: string;
}

export function getMyMembership(): Promise<Membership> {
  return get<Membership>('/memberships/me', undefined, true);
}

