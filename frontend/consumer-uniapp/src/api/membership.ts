import { get } from '@/utils/request';

export interface Membership {
  id: number;
  user_id: number;
  tier: 'tier_1' | 'tier_2' | 'tier_3' | 'tier_4' | 'tier_5';
  tier_name?: string | null;
  tier_level?: number | null;
  quarter_spend?: number | null;
  quarter_threshold?: number | null;
  points: number;
  annual_spend: number;
  created_at?: string;
  updated_at?: string;
}

export interface MembershipTier {
  id: number;
  code: string;
  name: string;
  level: number;
  quarter_spend_threshold: number;
  created_at?: string;
  updated_at?: string;
}

export function getMyMembership(): Promise<Membership> {
  return get<Membership>('/memberships/me', undefined, true);
}

export function getMembershipTiers(): Promise<MembershipTier[]> {
  return get<MembershipTier[]>('/memberships/tiers');
}
