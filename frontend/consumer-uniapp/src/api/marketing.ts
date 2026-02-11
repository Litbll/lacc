import { get } from '@/utils/request';

export interface MarketingCampaign {
  id: number;
  name: string;
  description?: string | null;
  status: string;
  start_at?: string | null;
  end_at?: string | null;
}

export function getCampaigns(): Promise<MarketingCampaign[]> {
  return get<MarketingCampaign[]>('/marketing/campaigns');
}
