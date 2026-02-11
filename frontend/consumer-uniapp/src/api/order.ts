import { get, post } from '@/utils/request';

export interface AddressCreate {
    name: string;
    phone: string;
    province?: string;
    city: string;
    district: string;
    detail: string;
}

export interface OrderItemInput {
    product_id: number;
    quantity: number;
}

export interface CreateOrderRequest {
    user_id: number;
    items: OrderItemInput[];
    address: AddressCreate;
    appointment_slot_id: number;
    cold_chain_type: string; // cold | frozen | normal
    payment_method: string; // online | cod ...
    notes?: string;
}

export interface Order {
    id: number;
    user_id: number;
    order_no: string;
    status: string;
    total_price: number;
    delivery_fee: number;
    appointment_slot_id?: number;
    cold_chain_type: string;
    payment_method: string;
    drone_id?: number;
    notes?: string;
    ship_name: string;
    ship_phone: string;
    ship_city: string;
    ship_district: string;
    ship_detail: string;
    ship_lat: number;
    ship_lng: number;
    created_at: string;
    updated_at: string;
    confirmed_at?: string | null;
}

export interface OrderItem {
    id: number;
    order_id: number;
    product_id: number;
    name: string;
    quantity: number;
    unit_price: number;
    total_price: number;
    cold_chain_type: string;
}

export interface OrderDetail extends Order {
    items?: OrderItem[];
}

export interface OrderTrackingAlert {
    id: number;
    message: string;
    temperature_c: number | null;
    min_temp: number | null;
    max_temp: number | null;
    created_at: string;
    acknowledged: boolean;
}

export interface OrderTrackingDrone {
    drone_id: number;
    lat: number;
    lng: number;
    altitude_m: number | null;
    speed_mps: number | null;
    battery_pct: number | null;
}

export interface OrderTracking {
    order_id: number;
    status: string;
    eta_minutes: number | null;
    temperature_c: number | null;
    humidity_pct: number | null;
    drone: OrderTrackingDrone | null;
    route: Array<{ seq: number; lat: number; lng: number }>;
    alerts: OrderTrackingAlert[];
    last_update: string | null;
}

export interface AppointmentSlot {
    id: number;
    slot_date: string;
    start_time: string;
    end_time: string;
    capacity: number;
    remaining: number;
    recommended: string;
}

/**
 * 创建订单
 */
export function createOrder(data: CreateOrderRequest): Promise<Order> {
    return post<Order>('/orders/create', data, true);
}

/**
 * 获取订单列表
 */
export function getOrderList(params?: { status?: string; limit?: number; offset?: number }): Promise<Order[]> {
    return get<Order[]>('/orders/me', params, true);
}

/**
 * 获取订单详情
 */
export function getOrderDetail(id: number): Promise<OrderDetail> {
    return get<OrderDetail>(`/orders/me/${id}`, undefined, true);
}

/**
 * 确认收货
 */
export function confirmOrder(id: number): Promise<Order> {
    return post<Order>(`/orders/${id}/confirm`, {}, true);
}

/**
 * 获取订单轨迹追踪
 */
export function getOrderTracking(id: number): Promise<OrderTracking> {
    return get<OrderTracking>(`/orders/${id}/tracking`, undefined, true);
}

/**
 * 获取可用配送时段
 */
export function getAvailableSlots(date?: string): Promise<{ date: string; slots: AppointmentSlot[] }> {
    return get<{ date: string; slots: AppointmentSlot[] }>('/appointments/available', { date });
}
