export type ApiEnvelope<T> = { ok: boolean; data: T }
export type AdminAccount = {
  id: number
  username: string
  display_name: string
  role: string
  role_codes?: string[]
  permissions?: string[]
  is_active: boolean
  last_login_at: string | null
  created_at: string
  updated_at: string
}
export type Department = {
  id: number
  name: string
  parent_id: number | null
  created_at: string
  updated_at: string
}
export type Role = {
  id: number
  code: string
  name: string
  description: string | null
  data_scope: string
  is_system: boolean
  created_at: string
  updated_at: string
  permission_codes?: string[]
}
export type Employee = AdminAccount & {
  department?: { id: number; name: string } | null
  roles?: Array<{ id: number; code: string; name: string }>
  department_id?: number | null
  supervisor_id?: number | null
}
export type EmployeeOption = {
  id: number
  username: string
  display_name: string
  department_id: number | null
}
export type ConsumerUser = {
  id: number
  name: string
  phone: string
  email: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}
export type LoginRequest = {
  username: string
  password: string
}
export type LoginResponse = {
  access_token: string
  token_type: 'bearer'
  account: AdminAccount
}
export type Product = {
  id: number
  name: string
  category: string
  category_name?: string
  price: number
  stock: number
  cold_chain_type: string
  rating: number
  sales: number
  sales_amount?: number
  description: string
  image_url: string | null
  created_at: string
  updated_at: string
}
export type ProductCategory = {
  id: number
  code: string
  name: string
  description: string | null
  is_active: boolean
  sort_order: number
  created_at: string
  updated_at: string
}
export type OrderItem = {
  id: number
  order_id: number
  product_id: number
  name: string
  quantity: number
  unit_price: number
  total_price: number
  cold_chain_type: string
  created_at: string
  updated_at: string
}
export type Order = {
  id: number
  order_no: string
  user_id: number
  status: string
  origin_delivery_point_id?: number | null
  total_price: number
  delivery_fee: number
  cold_chain_type: string
  payment_method: string
  drone_id: number | null
  ship_name: string
  ship_phone: string
  ship_city: string
  ship_district: string
  ship_detail: string
  ship_lat: number
  ship_lng: number
  created_at: string
  updated_at: string
}
export type OrderDetail = Order & { items: OrderItem[] }
export type Drone = {
  id: number
  drone_code: string
  sn_code: string
  status: string
  battery_pct: number | null
  payload_capacity_kg: number | null
  lat: number | null
  lng: number | null
  altitude_m: number | null
  speed_mps: number | null
  last_seen_at: string | null
  temperature_c?: number
  humidity_pct?: number
  total_flight_distance_m?: number
  flight_cycles?: number
  created_at: string
  updated_at: string
}
export type DroneTelemetry = {
  id: number
  drone_id: number
  order_id: number | null
  lat: number
  lng: number
  altitude_m: number
  speed_mps: number
  battery_pct: number
  temperature_c: number
  humidity_pct: number
  recorded_at: string
}
export type ColdChainAlert = {
  id: number
  order_id: number
  message: string
  temperature_c: number
  min_temp: number
  max_temp: number
  acknowledged: boolean
  created_at: string
}
export type DashboardMetrics = {
  drones_total: number
  drones_in_flight: number
  orders_total: number
  orders_by_status: Record<string, number>
  alerts_unacknowledged: number
  sales_total: number
  on_time_rate: number
  trends?: Record<
    'drones_total' | 'drones_in_flight' | 'orders_total' | 'alerts_unacknowledged' | 'sales_total' | 'on_time_rate',
    { pct: number; direction: 'up' | 'down' | 'flat'; label: string }
  >
  series?: {
    orders_hourly: Array<{ ts: string; count: number }>
    orders_daily: Array<{ date: string; created: number; delivered: number; cancelled: number }>
    alerts_daily: Array<{ date: string; created: number }>
    cold_chain_telemetry?: Array<{ ts: string; avg_temp: number; avg_humidity: number }>
  }
  top?: {
    products: Array<{ id: number; name: string; sales: number; rating: number }>
    delivery_points: Array<{ id: number; name: string; orders_7d: number }>
    order_heat_points?: Array<{ lat: number; lng: number }>
  }
}
export type DeliveryPoint = {
  id: number
  name: string
  address: string
  lat: number
  lng: number
  capacity: number
  temperature_min: number
  temperature_max: number
  status: string
  created_at: string
  updated_at: string
}
export type DeliveryPointOption = {
  id: number
  name: string
}
export type DeliveryPointInventoryRow = {
  id: number
  delivery_point_id: number
  product_id: number
  on_hand: number
  reserved: number
  product_name: string
  product_category: string
  product_category_name?: string
}
export type InventoryFlow = {
  id: number
  delivery_point_id: number
  product_id: number
  flow_type: string
  quantity: number
  source_order_id: number | null
  remarks: string | null
  created_at: string
}
export type ProcurementCategoryRule = {
  code: string
  name: string
  threshold: number
  manager_id: number | null
  manager_name: string | null
  staff: Array<{ id: number; display_name: string }>
}
export type ProcurementCategoryOption = {
  code: string
  name: string
}
export type ProcurementAlert = {
  id: number
  category_code: string
  product_id: number
  product_name: string
  product_category: string
  current_stock: number
  threshold: number
  status: string
  created_at: string
  updated_at: string
  manager?: { id: number; display_name: string } | null
  staff?: Array<{ id: number; display_name: string }>
}
export type ProcurementRequestItem = {
  product_id: number
  product_name: string
  quantity: number
}
export type ProcurementRequest = {
  id: number
  request_no: string
  category_code: string
  requester_id: number
  status: string
  remark: string | null
  created_at: string
  updated_at: string
  items: ProcurementRequestItem[]
}
export type ProcurementOrder = {
  id: number
  order_no: string
  request_id: number
  category_code: string
  status: string
  approved_by: number | null
  approved_at: string | null
  created_at: string
  updated_at: string
  items: ProcurementRequestItem[]
}
export type ProcurementReceiptItem = {
  product_id: number
  product_name: string
  expected_qty: number
  actual_qty: number
}
export type ProcurementReceipt = {
  id: number
  order_id: number
  order_no: string
  category_code: string
  delivery_point_id: number | null
  received_by: number
  verified_by: number | null
  verified_at: string | null
  status: string
  created_at: string
  updated_at: string
  items: ProcurementReceiptItem[]
}
export type MarketingCampaign = {
  id: number
  name: string
  description: string | null
  status: string
  start_at: string | null
  end_at: string | null
  created_at: string
  updated_at: string
}
export type CouponTemplate = {
  id: number
  code: string
  name: string
  coupon_type: string
  value: number
  min_spend: number
  max_discount: number | null
  total_limit: number | null
  per_user_limit: number | null
  issued_count: number
  used_count: number
  claimed_count?: number
  start_at: string | null
  end_at: string | null
  status: string
  created_at: string
  updated_at: string
}
export type CouponIssue = {
  id: number
  template_id: number
  user_id: number
  status: string
  issued_at: string | null
  expires_at: string | null
}
export type FeedbackItem = {
  id: number
  order_id: number
  user_id: number
  user_name: string
  rating: number
  comment: string
  photos: string[]
  created_at: string
  is_public?: boolean
  products?: Array<{ id: number; name: string }>
}
export type Payment = {
  id: number
  order_id: number
  amount: number
  method: string
  status: string
  idempotency_key: string | null
  created_at: string
  updated_at: string
}
export type MembershipTier = {
  id: number
  code: string
  name: string
  level: number
  quarter_spend_threshold: number
  created_at: string
  updated_at: string
}
export type FinanceEntry = {
  id: number
  entry_type: string
  source_type: string | null
  source_id: number | null
  amount: number
  occurred_at: string
  notes: string | null
  created_by: number | null
  created_at: string
  updated_at: string
}
export type FinanceSummary = {
  range: { start: string; end: string }
  totals: { income: number; cost: number; adjustment: number; profit: number }
  daily: Array<{ date: string; income: number; cost: number; adjustment: number; profit: number }>
}
export type FinanceReconciliation = {
  id: number
  period_start: string
  period_end: string
  status: string
  income_total: number
  cost_total: number
  adjustment_total: number
  profit_total: number
  discrepancy_total: number
  notes: string | null
  created_by: number | null
  closed_by: number | null
  closed_at: string | null
  created_at: string
  updated_at: string
}
export type DictOption = {
  value: string
  label: string
  tag?: 'success' | 'warning' | 'info' | 'danger'
}
export type AdminDicts = {
  common_all: DictOption
  order_status: DictOption[]
  order_status_filters: DictOption[]
  drone_status: DictOption[]
  delivery_point_status: DictOption[]
  cold_chain_type: DictOption[]
  product_sort: DictOption[]
  role_data_scope: DictOption[]
  procurement_alert_status: DictOption[]
  procurement_request_status: DictOption[]
  procurement_order_status: DictOption[]
  procurement_receipt_status: DictOption[]
  coupon_type: DictOption[]
  coupon_status: DictOption[]
  coupon_issue_status: DictOption[]
  campaign_status: DictOption[]
}
