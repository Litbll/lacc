import { get, post } from '@/utils/request';

export interface OrderItem {
    product_id: number;
    quantity: number;
    price: number;
}

export interface CreateOrderRequest {
    address_id: number;
    items: OrderItem[];
    delivery_slot_id?: number;
    cold_chain_mode: string; // 'FRESH' | 'FROZEN'
    remark?: string;
}

export interface Order {
    id: number;
    user_id: number;
    order_no: string;
    status: string;
    total_amount: number;
    delivery_fee: number;
    address_id: number;
    delivery_slot_id?: number;
    cold_chain_mode: string;
    drone_id?: number;
    remark?: string;
    created_at: string;
    updated_at: string;
}

/**
 * 创建订单
 */
export function createOrder(data: CreateOrderRequest): Promise<Order> {
    return post<Order>('/orders', data, true);
}

/**
 * 获取订单列表
 */
export function getOrderList(params?: { status?: string }): Promise<Order[]> {
    return get<Order[]>('/orders', params, true);
}

/**
 * 获取订单详情
 */
export function getOrderDetail(id: number): Promise<Order> {
    return get<Order>(`/orders/${id}`, undefined, true);
}

/**
 * 获取配送时段列表
 */
export function getDeliverySlots(date?: string): Promise<any[]> {
    return get<any[]>('/orders/delivery-slots', { date });
}
