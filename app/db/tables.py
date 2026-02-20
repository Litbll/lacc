from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    Text,
)

metadata = MetaData()

app_configs = Table(
    "app_configs",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("config_key", String(64), nullable=False),
    Column("payload_json", Text, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

app_dicts = Table(
    "app_dicts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("dict_key", String(64), nullable=False),
    Column("items_json", Text, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

delivery_points = Table(
    "delivery_points",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(100), nullable=False),
    Column("address", String(255), nullable=False),
    Column("lat", Float, nullable=False),
    Column("lng", Float, nullable=False),
    Column("capacity", Integer, nullable=False),
    Column("temperature_min", Float, nullable=False),
    Column("temperature_max", Float, nullable=False),
    Column("status", String(20), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

delivery_point_inventory = Table(
    "delivery_point_inventory",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("delivery_point_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("on_hand", Integer, nullable=False),
    Column("reserved", Integer, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

inventory_flows = Table(
    "inventory_flows",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("delivery_point_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("flow_type", String(16), nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("source_order_id", Integer, nullable=True),
    Column("remarks", String(255), nullable=True),
    Column("created_at", DateTime, nullable=False),
)

admin_accounts = Table(
    "admin_accounts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("username", String(64), nullable=False),
    Column("display_name", String(64), nullable=False),
    Column("role", String(32), nullable=False),
    Column("department_id", Integer, nullable=True),
    Column("supervisor_id", Integer, nullable=True),
    Column("hashed_password", String(255), nullable=False),
    Column("is_active", Boolean, nullable=False),
    Column("last_login_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

departments = Table(
    "departments",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(64), nullable=False),
    Column("parent_id", Integer, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

roles = Table(
    "roles",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(64), nullable=False),
    Column("name", String(64), nullable=False),
    Column("description", String(255), nullable=True),
    Column("data_scope", String(32), nullable=False, default="all"),
    Column("is_system", Boolean, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

permissions = Table(
    "permissions",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(128), nullable=False),
    Column("name", String(64), nullable=False),
    Column("description", String(255), nullable=True),
)

role_permissions = Table(
    "role_permissions",
    metadata,
    Column("role_id", Integer, primary_key=True),
    Column("permission_id", Integer, primary_key=True),
)

admin_account_roles = Table(
    "admin_account_roles",
    metadata,
    Column("admin_account_id", Integer, primary_key=True),
    Column("role_id", Integer, primary_key=True),
)

users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(64), nullable=False),
    Column("phone", String(32), nullable=False),
    Column("email", String(128), nullable=True),
    Column("hashed_password", String(255), nullable=True),
    Column("is_active", Boolean, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

user_profiles = Table(
    "user_profiles",
    metadata,
    Column("user_id", Integer, primary_key=True),
    Column("avatar_object_key", String(255), nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

addresses = Table(
    "addresses",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, nullable=False),
    Column("name", String(64), nullable=False),
    Column("phone", String(32), nullable=False),
    Column("province", String(64), nullable=True),
    Column("city", String(64), nullable=False),
    Column("district", String(64), nullable=False),
    Column("detail", String(255), nullable=False),
    Column("tag", String(32), nullable=True),
    Column("lat", Float, nullable=False),
    Column("lng", Float, nullable=False),
    Column("is_default", String(1), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

products = Table(
    "products",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(128), nullable=False),
    Column("category", String(64), nullable=False),
    Column("price", Float, nullable=False),
    Column("stock", Integer, nullable=False),
    Column("cold_chain_type", String(16), nullable=False),
    Column("rating", Float, nullable=False),
    Column("sales", Integer, nullable=False),
    Column("sales_amount", Float, nullable=False),
    Column("description", Text, nullable=False),
    Column("image_url", String(255), nullable=True),
    Column("weight", Float, nullable=False, default=0.5),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

product_categories = Table(
    "product_categories",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(64), nullable=False),
    Column("name", String(64), nullable=False),
    Column("description", String(255), nullable=True),
    Column("is_active", Boolean, nullable=False),
    Column("sort_order", Integer, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

carts = Table(
    "carts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

cart_items = Table(
    "cart_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("cart_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

drones = Table(
    "drones",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("drone_code", String(32), nullable=False),
    Column("sn_code", String(64), nullable=False),
    Column("status", String(24), nullable=False),
    Column("battery_pct", Integer, nullable=False),
    Column("payload_capacity_kg", Float, nullable=False),
    Column("lat", Float, nullable=True),
    Column("lng", Float, nullable=True),
    Column("altitude_m", Float, nullable=True),
    Column("speed_mps", Float, nullable=True),
    Column("last_seen_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

drone_telemetry = Table(
    "drone_telemetry",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("drone_id", Integer, nullable=False),
    Column("order_id", Integer, nullable=True),
    Column("lat", Float, nullable=False),
    Column("lng", Float, nullable=False),
    Column("altitude_m", Float, nullable=False),
    Column("speed_mps", Float, nullable=False),
    Column("battery_pct", Integer, nullable=False),
    Column("temperature_c", Float, nullable=False),
    Column("humidity_pct", Integer, nullable=False),
    Column("recorded_at", DateTime, nullable=False),
)

appointment_slots = Table(
    "appointment_slots",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("slot_date", Date, nullable=False),
    Column("start_time", DateTime, nullable=False),
    Column("end_time", DateTime, nullable=False),
    Column("capacity", Integer, nullable=False),
    Column("remaining", Integer, nullable=False),
    Column("recommended", String(1), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

orders = Table(
    "orders",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_no", String(32), nullable=False),
    Column("user_id", Integer, nullable=False),
    Column("appointment_slot_id", Integer, nullable=True),
    Column("drone_id", Integer, nullable=True),
    Column("origin_delivery_point_id", Integer, nullable=True),
    Column("status", String(24), nullable=False),
    Column("cold_chain_type", String(16), nullable=False),
    Column("payment_method", String(16), nullable=False),
    Column("delivery_fee", Float, nullable=False),
    Column("discount_amount", Float, nullable=False),
    Column("coupon_issue_id", Integer, nullable=True),
    Column("total_price", Float, nullable=False),
    Column("notes", Text, nullable=True),
    Column("eta_at", DateTime, nullable=True),
    Column("ship_name", String(64), nullable=False),
    Column("ship_phone", String(32), nullable=False),
    Column("ship_city", String(64), nullable=False),
    Column("ship_district", String(64), nullable=False),
    Column("ship_detail", String(255), nullable=False),
    Column("ship_lat", Float, nullable=False),
    Column("ship_lng", Float, nullable=False),
    Column("proof_photo_url", String(255), nullable=True),
    Column("confirmed_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

order_items = Table(
    "order_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("name", String(128), nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("unit_price", Float, nullable=False),
    Column("total_price", Float, nullable=False),
    Column("cold_chain_type", String(16), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

routes = Table(
    "routes",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("drone_id", Integer, nullable=False),
    Column("status", String(24), nullable=False),
    Column("total_distance_m", Float, nullable=False),
    Column("eta_minutes", Integer, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

route_orders = Table(
    "route_orders",
    metadata,
    Column("route_id", Integer, primary_key=True),
    Column("order_id", Integer, primary_key=True),
    Column("seq", Integer, nullable=False, default=1),  # Delivery sequence
)

payments = Table(
    "payments",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("amount", Float, nullable=False),
    Column("method", String(16), nullable=False),
    Column("status", String(16), nullable=False),
    Column("idempotency_key", String(64), nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

finance_entries = Table(
    "finance_entries",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("entry_type", String(16), nullable=False),
    Column("source_type", String(32), nullable=True),
    Column("source_id", Integer, nullable=True),
    Column("amount", Float, nullable=False),
    Column("occurred_at", DateTime, nullable=False),
    Column("notes", String(255), nullable=True),
    Column("created_by", Integer, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

finance_reconciliations = Table(
    "finance_reconciliations",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("period_start", Date, nullable=False),
    Column("period_end", Date, nullable=False),
    Column("status", String(16), nullable=False),
    Column("income_total", Float, nullable=False),
    Column("cost_total", Float, nullable=False),
    Column("adjustment_total", Float, nullable=False),
    Column("profit_total", Float, nullable=False),
    Column("discrepancy_total", Float, nullable=False),
    Column("notes", String(255), nullable=True),
    Column("created_by", Integer, nullable=True),
    Column("closed_by", Integer, nullable=True),
    Column("closed_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

route_points = Table(
    "route_points",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("route_id", Integer, nullable=False),
    Column("seq", Integer, nullable=False),
    Column("lat", Float, nullable=False),
    Column("lng", Float, nullable=False),
)

cold_chain_alerts = Table(
    "cold_chain_alerts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("temperature_c", Float, nullable=False),
    Column("min_temp", Float, nullable=False),
    Column("max_temp", Float, nullable=False),
    Column("message", String(255), nullable=False),
    Column("resolved_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

memberships = Table(
    "memberships",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, nullable=False),
    Column("tier", String(32), nullable=False),
    Column("points", Integer, nullable=False),
    Column("annual_spend", Float, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

feedback = Table(
    "feedback",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("user_id", Integer, nullable=False),
    Column("rating", Integer, nullable=False),
    Column("comment", Text, nullable=False),
    Column("photos_json", Text, nullable=True),
    Column("is_public", Boolean, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

membership_tiers = Table(
    "membership_tiers",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(32), nullable=False),
    Column("name", String(64), nullable=False),
    Column("level", Integer, nullable=False),
    Column("quarter_spend_threshold", Float, nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

membership_ledger = Table(
    "membership_ledger",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("user_id", Integer, nullable=False),
    Column("order_id", Integer, nullable=False),
    Column("points_change", Integer, nullable=False),
    Column("spend_amount", Float, nullable=False),
    Column("created_at", DateTime, nullable=False),
)

marketing_campaigns = Table(
    "marketing_campaigns",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(128), nullable=False),
    Column("description", Text, nullable=True),
    Column("status", String(16), nullable=False),
    Column("start_at", DateTime, nullable=True),
    Column("end_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

coupon_templates = Table(
    "coupon_templates",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("code", String(64), nullable=False),
    Column("name", String(128), nullable=False),
    Column("coupon_type", String(32), nullable=False),
    Column("value", Float, nullable=False),
    Column("min_spend", Float, nullable=False),
    Column("max_discount", Float, nullable=True),
    Column("total_limit", Integer, nullable=True),
    Column("per_user_limit", Integer, nullable=True),
    Column("issued_count", Integer, nullable=False),
    Column("used_count", Integer, nullable=False),
    Column("start_at", DateTime, nullable=True),
    Column("end_at", DateTime, nullable=True),
    Column("status", String(16), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

coupon_issues = Table(
    "coupon_issues",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("template_id", Integer, nullable=False),
    Column("user_id", Integer, nullable=False),
    Column("status", String(16), nullable=False),
    Column("issued_at", DateTime, nullable=False),
    Column("used_at", DateTime, nullable=True),
    Column("expires_at", DateTime, nullable=True),
    Column("order_id", Integer, nullable=True),
)

procurement_category_rules = Table(
    "procurement_category_rules",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("category_code", String(64), nullable=False),
    Column("threshold", Integer, nullable=False),
    Column("manager_id", Integer, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

procurement_category_staff = Table(
    "procurement_category_staff",
    metadata,
    Column("category_code", String(64), primary_key=True),
    Column("admin_id", Integer, primary_key=True),
)

procurement_alerts = Table(
    "procurement_alerts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("category_code", String(64), nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("current_stock", Integer, nullable=False),
    Column("threshold", Integer, nullable=False),
    Column("status", String(16), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

procurement_requests = Table(
    "procurement_requests",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("request_no", String(32), nullable=False),
    Column("category_code", String(64), nullable=False),
    Column("requester_id", Integer, nullable=False),
    Column("status", String(16), nullable=False),
    Column("remark", String(255), nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

procurement_request_items = Table(
    "procurement_request_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("request_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("quantity", Integer, nullable=False),
)

procurement_orders = Table(
    "procurement_orders",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_no", String(32), nullable=False),
    Column("request_id", Integer, nullable=False),
    Column("category_code", String(64), nullable=False),
    Column("status", String(16), nullable=False),
    Column("approved_by", Integer, nullable=True),
    Column("approved_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

procurement_order_items = Table(
    "procurement_order_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("quantity", Integer, nullable=False),
)

procurement_receipts = Table(
    "procurement_receipts",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("order_id", Integer, nullable=False),
    Column("delivery_point_id", Integer, nullable=True),
    Column("received_by", Integer, nullable=False),
    Column("status", String(16), nullable=False),
    Column("verified_by", Integer, nullable=True),
    Column("verified_at", DateTime, nullable=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

procurement_receipt_items = Table(
    "procurement_receipt_items",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("receipt_id", Integer, nullable=False),
    Column("product_id", Integer, nullable=False),
    Column("expected_qty", Integer, nullable=False),
    Column("actual_qty", Integer, nullable=False),
)

geofences = Table(
    "geofences",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("name", String(128), nullable=False),
    Column("fence_type", String(32), nullable=False, default="forbidden"),  # forbidden, restricted
    Column("geometry_json", Text, nullable=False),  # GeoJSON or list of points
    Column("is_active", Boolean, nullable=False, default=True),
    Column("created_at", DateTime, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)
