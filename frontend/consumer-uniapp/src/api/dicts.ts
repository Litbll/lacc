import { get } from '@/utils/request';

export interface DictOption {
  value: string;
  label: string;
  tag?: string;
}

export interface PublicDicts {
  coupon_type?: DictOption[];
  coupon_status?: DictOption[];
  coupon_issue_status?: DictOption[];
  order_status?: DictOption[];
}

export function getPublicDicts(): Promise<PublicDicts> {
  return get<PublicDicts>('/dicts');
}
