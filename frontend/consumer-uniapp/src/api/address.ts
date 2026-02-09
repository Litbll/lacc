import { get, post, put, del } from '@/utils/request';

export interface Address {
  id: number;
  user_id: number;
  name: string;
  phone: string;
  province: string;
  city: string;
  district: string;
  detail: string;
  tag?: string;
  is_default: string;
  created_at?: string;
  updated_at?: string;
}

export interface AddressCreate {
  name: string;
  phone: string;
  province?: string;
  city: string;
  district: string;
  detail: string;
  tag?: string;
  is_default?: boolean;
}

export interface AddressUpdate {
  name?: string;
  phone?: string;
  province?: string;
  city?: string;
  district?: string;
  detail?: string;
  tag?: string;
  is_default?: boolean;
}

/**
 * 获取地址列表
 */
export function getAddressList(): Promise<Address[]> {
  return get<{ ok: boolean; data: Address[] }>('/addresses', undefined, true)
    .then(res => res.data || []);
}

/**
 * 创建地址
 */
export function createAddress(data: AddressCreate): Promise<Address> {
  return post<{ ok: boolean; data: Address }>('/addresses', data, true)
    .then(res => res.data);
}

/**
 * 更新地址
 */
export function updateAddress(id: number, data: AddressUpdate): Promise<Address> {
  return put<{ ok: boolean; data: Address }>(`/addresses/${id}`, data, true)
    .then(res => res.data);
}

/**
 * 删除地址
 */
export function deleteAddress(id: number): Promise<void> {
  return del<{ ok: boolean }>(`/addresses/${id}`, true)
    .then(() => {});
}

/**
 * 设置默认地址
 */
export function setDefaultAddress(id: number): Promise<Address> {
  return post<{ ok: boolean; data: Address }>(`/addresses/${id}/set-default`, {}, true)
    .then(res => res.data);
}
