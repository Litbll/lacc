-- Low-Altitude Cold-Chain Logistics Platform

-- MySQL 8.0+ schema (utf8mb4)

--

-- 使用方式：

-- 1) 创建数据库并导入本文件（建议用客户端执行）

-- 2) 在后端`.env` 配置 DATABASE_URL 指向该库

--

-- 默认管理端账号（可自行修改/删除）：

-- username=admin

-- password=123456



SET NAMES utf8mb4;

SET FOREIGN_KEY_CHECKS = 0;



-- ----------------------------

-- Departments (for employees)

-- ----------------------------

DROP TABLE IF EXISTS `departments`;

CREATE TABLE `departments` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `name` VARCHAR(64) NOT NULL,

  `parent_id` INT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_departments_name` (`name`),

  KEY `ix_departments_parent_id` (`parent_id`),

  CONSTRAINT `fk_departments_parent_id` FOREIGN KEY (`parent_id`) REFERENCES `departments` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `departments` (`name`)

VALUES

('市场部'), ('采购部'), ('财务部'), ('配送管理部'), ('仓储部'), ('技术部')

ON DUPLICATE KEY UPDATE `name` = VALUES(`name`);



-- ----------------------------

-- Admin accounts (employees)

-- ----------------------------

DROP TABLE IF EXISTS `admin_accounts`;

CREATE TABLE `admin_accounts` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `username` VARCHAR(64) NOT NULL,

  `display_name` VARCHAR(64) NOT NULL DEFAULT '管理员',
  `role` VARCHAR(32) NOT NULL DEFAULT 'admin',

  `department_id` INT NULL,

  `supervisor_id` INT NULL,

  `hashed_password` VARCHAR(255) NOT NULL,

  `is_active` TINYINT(1) NOT NULL DEFAULT 1,

  `last_login_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_admin_accounts_username` (`username`),

  KEY `ix_admin_accounts_username` (`username`),

  KEY `ix_admin_accounts_department_id` (`department_id`),

  KEY `ix_admin_accounts_supervisor_id` (`supervisor_id`),

  CONSTRAINT `fk_admin_accounts_department_id` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON DELETE SET NULL,

  CONSTRAINT `fk_admin_accounts_supervisor_id` FOREIGN KEY (`supervisor_id`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `admin_accounts` (`username`, `display_name`, `role`, `hashed_password`, `is_active`)
VALUES
('admin', '系统管理员', 'admin', 'pbkdf2_sha256$210000$_98vpJ3r0iiU-NUHi-8kZA$GVkWdMOLamKzh8uaQBTisnfhb2BD7um08Y8-AA9I6V0', 1)
ON DUPLICATE KEY UPDATE
  `display_name` = VALUES(`display_name`),
  `role` = VALUES(`role`),
  `hashed_password` = VALUES(`hashed_password`),
  `is_active` = VALUES(`is_active`);

-- ----------------------------
-- App configs & dicts
-- ----------------------------
DROP TABLE IF EXISTS `app_configs`;
CREATE TABLE `app_configs` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `config_key` VARCHAR(64) NOT NULL,
  `payload_json` TEXT NOT NULL,
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_app_configs_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

DROP TABLE IF EXISTS `app_dicts`;
CREATE TABLE `app_dicts` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `dict_key` VARCHAR(64) NOT NULL,
  `items_json` TEXT NOT NULL,
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_app_dicts_key` (`dict_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------
-- RBAC (roles & permissions)
-- ----------------------------
DROP TABLE IF EXISTS `admin_account_roles`;

DROP TABLE IF EXISTS `role_permissions`;

DROP TABLE IF EXISTS `permissions`;

DROP TABLE IF EXISTS `roles`;



CREATE TABLE `roles` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `code` VARCHAR(64) NOT NULL,

  `name` VARCHAR(64) NOT NULL,

  `description` VARCHAR(255) NULL,

  `data_scope` VARCHAR(32) NOT NULL DEFAULT 'all',

  `is_system` TINYINT(1) NOT NULL DEFAULT 0,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_roles_code` (`code`),

  KEY `ix_roles_code` (`code`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `permissions` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `code` VARCHAR(128) NOT NULL,

  `name` VARCHAR(64) NOT NULL,

  `description` VARCHAR(255) NULL,

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_permissions_code` (`code`),

  KEY `ix_permissions_code` (`code`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `role_permissions` (

  `role_id` INT NOT NULL,

  `permission_id` INT NOT NULL,

  PRIMARY KEY (`role_id`, `permission_id`),

  KEY `ix_role_permissions_permission_id` (`permission_id`),

  CONSTRAINT `fk_role_permissions_role_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_role_permissions_permission_id` FOREIGN KEY (`permission_id`) REFERENCES `permissions` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `admin_account_roles` (

  `admin_account_id` INT NOT NULL,

  `role_id` INT NOT NULL,

  PRIMARY KEY (`admin_account_id`, `role_id`),

  KEY `ix_admin_account_roles_role_id` (`role_id`),

  CONSTRAINT `fk_admin_account_roles_admin_account_id` FOREIGN KEY (`admin_account_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_admin_account_roles_role_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `roles` (`code`, `name`, `description`, `is_system`)

VALUES

('super_admin', '超级管理员', '拥有全部权限', 1),

('market_manager', '市场部经理', '市场部负责人，可管理本部门员工与活动', 1),

('market_staff', '市场部员工', '负责活动执行、上新等', 1),

('procurement_manager', '采购部经理', '采购负责人，可审批采购申请', 1),

('procurement_staff', '采购部员工', '负责采购执行', 1),

('finance_manager', '财务部经理', '财务负责人，可查看与导出财务报表', 1),

('finance_staff', '财务部员工', '负责对账与日常财务处理', 1),

('delivery_manager', '配送管理部主管', '配送负责人，可调度无人机与配送任务', 1),

('delivery_staff', '配送调度员', '负责派单与异常处理', 1),

('warehouse_manager', '仓储管理员', '负责入库/出库/盘点', 1)

ON DUPLICATE KEY UPDATE

  `name` = VALUES(`name`),

  `description` = VALUES(`description`),

  `is_system` = VALUES(`is_system`);



INSERT INTO `permissions` (`code`, `name`, `description`)

VALUES

('dashboard:read', '查看仪表盘', '查看运营核心指标'),

('system:rbac:read', '查看角色权限', '查看角色/权限/分配关系'),

('system:rbac:write', '管理角色权限', '创建/编辑/删除角色与权限分配'),

('system:employee:manage', '管理员工', '创建/编辑/禁用员工账号'),

('system:consumer:manage', '管理消费者', '查看/禁用/重置消费者账号'),

('product:read', '查看商品', '商品列表与详情'),

('product:create', '新增商品', '创建商品'),

('product:update', '编辑商品', '编辑商品信息'),

('product:delete', '删除商品', '删除商品'),

('product:import', '批量导入商品', '导入商品数据'),

('product-category:manage', '分类管理', '维护商品分类'),

('inventory:read', '查看库存', '查看库存与库存流水'),

('inventory:adjust', '调整库存', '入库/出库/库存调整'),

('order:read', '查看订单', '订单列表与详情'),

('order:dispatch', '派单配送', '订单派单/分配无人机'),

('order:status', '更新订单状态', '更新订单状态'),

('order:address', '修改订单地址', '订单地址调整与改派'),

('delivery-point:manage', '配送点管理', '配送点维护'),

('drone:read', '查看无人机', '查看无人机与监控'),

('drone:create', '新增无人机', '新增无人机'),

('drone:update', '编辑无人机', '编辑无人机'),

('alert:read', '查看告警', '冷链告警与系统提醒'),

('marketing:campaign:manage', '活动管理', '活动创建与维护'),

('marketing:coupon:manage', '优惠券管理', '优惠券模板维护'),

('marketing:coupon:issue', '发放优惠券', '优惠券发放与核销'),

('membership:read', '查看会员', '查看会员等级与积分'),

('feedback:read', '评价管理', '查看评价与反馈'),

('procurement:rule:manage', '采购规则管理', '阈值与负责人设置'),

('procurement:alert:read', '采购提醒', '采购提醒查看与处理'),

('procurement:request:create', '采购申请', '创建采购申请'),

('procurement:request:approve', '采购申请审批', '审核采购申请'),

('procurement:order:manage', '采购单管理', '采购单创建与更新'),

('procurement:order:approve', '采购单审批', '审批采购单'),

('procurement:receipt:verify', '入库核验', '入库单比对与核验'),

('finance:read', '财务查看', '查看收入/成本/报表'),

('finance:manage', '财务管理', '收入成本/利润报表/对账'),

('delivery:manage', '配送管理', '无人机配送任务与冷链监控'),

('warehouse:manage', '仓储管理', '库存/入库/出库/流水'),

('market:manage', '市场管理', '活动/优惠券/会员/上新')

ON DUPLICATE KEY UPDATE

  `name` = VALUES(`name`),

  `description` = VALUES(`description`);



-- 超级管理员：全量权限
INSERT IGNORE INTO `role_permissions` (`role_id`, `permission_id`)
SELECT r.id, p.id
FROM roles r, permissions p
WHERE r.code = 'super_admin';

-- 采购部经理：采购全流程权限 + 仪表盘
INSERT IGNORE INTO `role_permissions` (`role_id`, `permission_id`)
SELECT r.id, p.id
FROM roles r, permissions p
WHERE r.code = 'procurement_manager' 
AND p.code IN ('dashboard:read', 'procurement:rule:manage', 'procurement:alert:read', 'procurement:request:create', 'procurement:request:approve', 'procurement:order:manage', 'procurement:order:approve', 'procurement:receipt:verify');

-- 仓储管理员：库存管理 + 仪表盘
INSERT IGNORE INTO `role_permissions` (`role_id`, `permission_id`)
SELECT r.id, p.id
FROM roles r, permissions p
WHERE r.code = 'warehouse_manager'
AND p.code IN ('dashboard:read', 'inventory:read', 'inventory:adjust', 'delivery-point:manage', 'warehouse:manage');

-- 财务经理：财务管理 + 仪表盘
INSERT IGNORE INTO `role_permissions` (`role_id`, `permission_id`)
SELECT r.id, p.id
FROM roles r, permissions p
WHERE r.code = 'finance_manager'
AND p.code IN ('dashboard:read', 'finance:read', 'finance:manage');



-- 默认 admin 账号绑定为超级管理员（若已存在则忽略）

INSERT IGNORE INTO `admin_account_roles` (`admin_account_id`, `role_id`)

SELECT a.id, r.id

FROM admin_accounts a

JOIN roles r ON r.code = 'super_admin'

WHERE a.username = 'admin';



-- ----------------------------

-- Users & addresses

-- ----------------------------

DROP TABLE IF EXISTS `addresses`;

DROP TABLE IF EXISTS `users`;



CREATE TABLE `users` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `name` VARCHAR(64) NOT NULL,

  `phone` VARCHAR(32) NOT NULL,

  `email` VARCHAR(128) NULL,

  `hashed_password` VARCHAR(255) NULL,

  `is_active` TINYINT(1) NOT NULL DEFAULT 1,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_users_phone` (`phone`),

  UNIQUE KEY `uq_users_email` (`email`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- 用户扩展信息（头像等，避免频繁改 users 表）

DROP TABLE IF EXISTS `user_profiles`;

CREATE TABLE `user_profiles` (

  `user_id` INT NOT NULL,

  `avatar_object_key` VARCHAR(255) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`user_id`),

  CONSTRAINT `fk_user_profiles_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `addresses` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `user_id` INT NOT NULL,

  `name` VARCHAR(64) NOT NULL,

  `phone` VARCHAR(32) NOT NULL,

  `province` VARCHAR(64) NULL,

  `city` VARCHAR(64) NOT NULL,

  `district` VARCHAR(64) NOT NULL,

  `detail` VARCHAR(255) NOT NULL,

  `tag` VARCHAR(32) NULL,

  `lat` DOUBLE NOT NULL,

  `lng` DOUBLE NOT NULL,

  `is_default` CHAR(1) NOT NULL DEFAULT 'N',

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_addresses_user_id` (`user_id`),

  CONSTRAINT `fk_addresses_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Products

-- ----------------------------

DROP TABLE IF EXISTS `product_categories`;

CREATE TABLE `product_categories` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `code` VARCHAR(64) NOT NULL,

  `name` VARCHAR(64) NOT NULL,

  `description` VARCHAR(255) NULL,

  `is_active` TINYINT(1) NOT NULL DEFAULT 1,

  `sort_order` INT NOT NULL DEFAULT 0,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_product_categories_code` (`code`),

  UNIQUE KEY `uq_product_categories_name` (`name`),

  KEY `ix_product_categories_active` (`is_active`),

  KEY `ix_product_categories_sort` (`sort_order`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `product_categories` (`code`, `name`, `description`, `is_active`, `sort_order`)

VALUES

('fruit', '水果', '新鲜水果与果蔬', 1, 10),

('seafood', '海鲜', '海鲜水产与冷链海产', 1, 20),

('dairy', '乳制品', '牛奶/酸奶/奶酪', 1, 30),

('meat', '肉类', '禽畜肉与冷冻肉制品', 1, 40)

ON DUPLICATE KEY UPDATE

  `name` = VALUES(`name`),

  `description` = VALUES(`description`),

  `is_active` = VALUES(`is_active`),

  `sort_order` = VALUES(`sort_order`);



DROP TABLE IF EXISTS `products`;

CREATE TABLE `products` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `name` VARCHAR(128) NOT NULL,

  `category` VARCHAR(64) NOT NULL,

  `price` DOUBLE NOT NULL,
  `stock` INT NOT NULL DEFAULT 0,
  `cold_chain_type` VARCHAR(16) NOT NULL,

  `rating` DOUBLE NOT NULL DEFAULT 0,

  `sales` INT NOT NULL DEFAULT 0,

  `sales_amount` DOUBLE NOT NULL DEFAULT 0,

  `description` TEXT NOT NULL,

  `image_url` VARCHAR(255) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_products_name` (`name`),

  KEY `ix_products_category` (`category`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `products` (
  `name`, `category`, `price`, `cold_chain_type`, `rating`, `sales`, `sales_amount`, `description`, `image_url`
)
VALUES
('智利车厘子 2kg', 'fruit', 169.00, 'cold', 4.8, 120, 20280.0, '新鲜直达，合礼赠与家庭分享', NULL),
('阳澄湖大闸蟹 8只装', 'seafood', 268.00, 'cold', 4.7, 86, 23048.0, '鲜活保鲜，冷链直达', NULL),
('三文鱼刺身 500g', 'seafood', 128.00, 'cold', 4.6, 98, 12544.0, '深海原切，冷链锁鲜', NULL),
('安佳纯牛奶 12盒', 'dairy', 58.00, 'normal', 4.5, 220, 12760.0, '日常家庭补给', NULL),
('进口黄油 250g', 'dairy', 32.50, 'cold', 4.4, 75, 2437.5, '烘焙常备', NULL),
('黑猪五花肉 1kg', 'meat', 68.00, 'cold', 4.6, 140, 9520.0, '肉质细嫩，合煎炒炖煮', NULL),
('牛排组合 1kg', 'meat', 158.00, 'frozen', 4.7, 112, 17696.0, '原切牛排组合', NULL),
('草莓礼盒 1.5kg', 'fruit', 99.00, 'cold', 4.5, 95, 9405.0, '颗粒饱满，香甜多汁', NULL);



-- ----------------------------

-- Carts

-- ----------------------------

DROP TABLE IF EXISTS `cart_items`;

DROP TABLE IF EXISTS `carts`;



CREATE TABLE `carts` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `user_id` INT NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_carts_user_id` (`user_id`),

  CONSTRAINT `fk_carts_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `cart_items` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `cart_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `quantity` INT NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_cart_items_cart_product` (`cart_id`, `product_id`),

  KEY `ix_cart_items_cart_id` (`cart_id`),

  KEY `ix_cart_items_product_id` (`product_id`),

  CONSTRAINT `fk_cart_items_cart_id` FOREIGN KEY (`cart_id`) REFERENCES `carts` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_cart_items_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Drones & telemetry

-- ----------------------------

DROP TABLE IF EXISTS `drone_telemetry`;

DROP TABLE IF EXISTS `drones`;



CREATE TABLE `drones` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `drone_code` VARCHAR(32) NOT NULL,

  `sn_code` VARCHAR(64) NOT NULL,

  `status` VARCHAR(24) NOT NULL,

  `battery_pct` INT NOT NULL,

  `payload_capacity_kg` DOUBLE NOT NULL,

  `lat` DOUBLE NULL,

  `lng` DOUBLE NULL,

  `altitude_m` DOUBLE NULL,

  `speed_mps` DOUBLE NULL,

  `last_seen_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_drones_drone_code` (`drone_code`),

  UNIQUE KEY `uq_drones_sn_code` (`sn_code`),

  KEY `ix_drones_drone_code` (`drone_code`),

  KEY `ix_drones_status` (`status`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `drones` (`drone_code`, `sn_code`, `status`, `battery_pct`, `payload_capacity_kg`, `lat`, `lng`, `altitude_m`, `speed_mps`, `last_seen_at`)

VALUES

('DR-001', 'SN-LACC-DR-0001', 'idle', 86, 2.5, 39.909, 116.397, 0, 0, NOW()),

('DR-002', 'SN-LACC-DR-0002', 'maintenance', 45, 3.0, 39.904, 116.405, 0, 0, NOW()),

('DR-003', 'SN-LACC-DR-0003', 'in_flight', 72, 2.0, 39.915, 116.389, 120, 12.5, NOW()),

('DR-004', 'SN-LACC-DR-0004', 'idle', 95, 1.8, 39.908, 116.412, 0, 0, NOW()),

('DR-005', 'SN-LACC-DR-0005', 'offline', 12, 2.2, NULL, NULL, NULL, NULL, NULL),

('DR-006', 'SN-LACC-DR-0006', 'idle', 78, 2.8, 39.902, 116.401, 0, 0, NOW()),

('DR-007', 'SN-LACC-DR-0007', 'idle', 88, 2.6, 39.913, 116.418, 0, 0, NOW()),

('DR-008', 'SN-LACC-DR-0008', 'maintenance', 40, 3.2, 39.920, 116.392, 0, 0, NOW()),

('DR-009', 'SN-LACC-DR-0009', 'idle', 92, 2.0, 39.907, 116.384, 0, 0, NOW()),

('DR-010', 'SN-LACC-DR-0010', 'in_flight', 67, 2.4, 39.916, 116.409, 130, 11.8, NOW());



CREATE TABLE `drone_telemetry` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `drone_id` INT NOT NULL,

  `order_id` INT NULL,

  `lat` DOUBLE NOT NULL,

  `lng` DOUBLE NOT NULL,

  `altitude_m` DOUBLE NOT NULL,

  `speed_mps` DOUBLE NOT NULL,

  `battery_pct` INT NOT NULL,

  `temperature_c` DOUBLE NOT NULL,

  `humidity_pct` INT NOT NULL,

  `recorded_at` DATETIME(6) NOT NULL,

  PRIMARY KEY (`id`),

  KEY `ix_drone_telemetry_drone_id` (`drone_id`),

  KEY `ix_drone_telemetry_order_id` (`order_id`),

  KEY `ix_drone_telemetry_recorded_at` (`recorded_at`),

  CONSTRAINT `fk_drone_telemetry_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Appointment slots

-- ----------------------------

DROP TABLE IF EXISTS `appointment_slots`;

CREATE TABLE `appointment_slots` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `slot_date` DATE NOT NULL,

  `start_time` DATETIME(6) NOT NULL,

  `end_time` DATETIME(6) NOT NULL,

  `capacity` INT NOT NULL,

  `remaining` INT NOT NULL,

  `recommended` CHAR(1) NOT NULL DEFAULT 'N',

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_appointment_slots_slot` (`slot_date`, `start_time`, `end_time`),

  KEY `ix_appointment_slots_slot_date` (`slot_date`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Delivery points & inventory

-- ----------------------------

DROP TABLE IF EXISTS `inventory_flows`;

DROP TABLE IF EXISTS `delivery_point_inventory`;

DROP TABLE IF EXISTS `delivery_points`;



CREATE TABLE `delivery_points` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `name` VARCHAR(100) NOT NULL,

  `address` VARCHAR(255) NOT NULL,

  `lat` DOUBLE NOT NULL,

  `lng` DOUBLE NOT NULL,

  `capacity` INT NOT NULL DEFAULT 0,

  `temperature_min` DOUBLE NOT NULL DEFAULT 0,

  `temperature_max` DOUBLE NOT NULL DEFAULT 8,

  `status` VARCHAR(20) NOT NULL DEFAULT 'active',

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_delivery_points_address` (`address`),

  KEY `ix_delivery_points_status` (`status`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `delivery_point_inventory` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `delivery_point_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `on_hand` INT NOT NULL DEFAULT 0,
  `reserved` INT NOT NULL DEFAULT 0,
  `version` INT NOT NULL DEFAULT 0,
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_delivery_point_inventory_point_product` (`delivery_point_id`, `product_id`),

  KEY `ix_delivery_point_inventory_delivery_point_id` (`delivery_point_id`),

  KEY `ix_delivery_point_inventory_product_id` (`product_id`),

  CONSTRAINT `fk_delivery_point_inventory_delivery_point_id`

    FOREIGN KEY (`delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_delivery_point_inventory_product_id`

    FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `inventory_flows` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `delivery_point_id` INT NOT NULL,

  `product_id` INT NOT NULL,
  `flow_type` VARCHAR(16) NOT NULL COMMENT 'inbound, outbound, reserve, release, adjust',
  `quantity` INT NOT NULL,
  `source_order_id` INT NULL,
  `operator_id` INT NULL,
  `remarks` VARCHAR(255) NULL,
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_inventory_flows_delivery_point_id` (`delivery_point_id`),

  KEY `ix_inventory_flows_product_id` (`product_id`),

  KEY `ix_inventory_flows_source_order_id` (`source_order_id`),

  KEY `ix_inventory_flows_created_at` (`created_at`),

  CONSTRAINT `fk_inventory_flows_delivery_point_id`

    FOREIGN KEY (`delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_inventory_flows_product_id`

    FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Orders

-- ----------------------------

DROP TABLE IF EXISTS `feedback`;

DROP TABLE IF EXISTS `cold_chain_alerts`;

DROP TABLE IF EXISTS `route_points`;

DROP TABLE IF EXISTS `routes`;

DROP TABLE IF EXISTS `payments`;

DROP TABLE IF EXISTS `order_items`;

DROP TABLE IF EXISTS `orders`;



CREATE TABLE `orders` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_no` VARCHAR(32) NOT NULL,

  `user_id` INT NOT NULL,

  `appointment_slot_id` INT NULL,

  `drone_id` INT NULL,

  `origin_delivery_point_id` INT NULL,

  `status` VARCHAR(24) NOT NULL,

  `cold_chain_type` VARCHAR(16) NOT NULL,

  `payment_method` VARCHAR(16) NOT NULL,

  `delivery_fee` DOUBLE NOT NULL,

  `discount_amount` DOUBLE NOT NULL DEFAULT 0,

  `coupon_issue_id` INT NULL,

  `total_price` DOUBLE NOT NULL,

  `notes` TEXT NULL,

  `eta_at` DATETIME(6) NULL,

  `ship_name` VARCHAR(64) NOT NULL,

  `ship_phone` VARCHAR(32) NOT NULL,

  `ship_city` VARCHAR(64) NOT NULL,

  `ship_district` VARCHAR(64) NOT NULL,

  `ship_detail` VARCHAR(255) NOT NULL,

  `ship_lat` DOUBLE NOT NULL,

  `ship_lng` DOUBLE NOT NULL,

  `confirmed_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_orders_order_no` (`order_no`),

  KEY `ix_orders_order_no` (`order_no`),

  KEY `ix_orders_user_id` (`user_id`),

  KEY `ix_orders_drone_id` (`drone_id`),

  KEY `ix_orders_origin_delivery_point_id` (`origin_delivery_point_id`),

  KEY `ix_orders_coupon_issue_id` (`coupon_issue_id`),

  KEY `ix_orders_status` (`status`),

  CONSTRAINT `fk_orders_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT,

  CONSTRAINT `fk_orders_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE SET NULL,

  CONSTRAINT `fk_orders_origin_delivery_point_id` FOREIGN KEY (`origin_delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE SET NULL,

  CONSTRAINT `fk_orders_appointment_slot_id` FOREIGN KEY (`appointment_slot_id`) REFERENCES `appointment_slots` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `order_items` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `name` VARCHAR(128) NOT NULL,

  `quantity` INT NOT NULL,

  `unit_price` DOUBLE NOT NULL,

  `total_price` DOUBLE NOT NULL,

  `cold_chain_type` VARCHAR(16) NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_order_items_order_id` (`order_id`),

  KEY `ix_order_items_product_id` (`product_id`),

  CONSTRAINT `fk_order_items_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_order_items_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Payments (minimal, for payment-service)

-- ----------------------------

CREATE TABLE `payments` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `amount` DOUBLE NOT NULL,

  `method` VARCHAR(16) NOT NULL,

  `status` VARCHAR(16) NOT NULL,

  `idempotency_key` VARCHAR(64) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_payments_order_id` (`order_id`),

  UNIQUE KEY `uq_payments_idempotency_key` (`idempotency_key`),

  KEY `ix_payments_order_id` (`order_id`),

  CONSTRAINT `fk_payments_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Routes

-- ----------------------------

CREATE TABLE `routes` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `drone_id` INT NOT NULL,

  `status` VARCHAR(24) NOT NULL,

  `total_distance_m` DOUBLE NOT NULL,

  `eta_minutes` INT NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_routes_order_id` (`order_id`),

  KEY `ix_routes_drone_id` (`drone_id`),

  CONSTRAINT `fk_routes_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_routes_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE RESTRICT

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `route_points` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `route_id` INT NOT NULL,

  `seq` INT NOT NULL,

  `lat` DOUBLE NOT NULL,

  `lng` DOUBLE NOT NULL,

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_route_points_route_seq` (`route_id`, `seq`),

  KEY `ix_route_points_route_id` (`route_id`),

  CONSTRAINT `fk_route_points_route_id` FOREIGN KEY (`route_id`) REFERENCES `routes` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Cold chain alerts

-- ----------------------------

CREATE TABLE `cold_chain_alerts` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `temperature_c` DOUBLE NOT NULL,

  `min_temp` DOUBLE NOT NULL,

  `max_temp` DOUBLE NOT NULL,

  `message` VARCHAR(255) NOT NULL,

  `resolved_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_cold_chain_alerts_order_id` (`order_id`),

  CONSTRAINT `fk_cold_chain_alerts_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Memberships

-- ----------------------------

DROP TABLE IF EXISTS `memberships`;

CREATE TABLE `memberships` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `user_id` INT NOT NULL,

  `tier` VARCHAR(32) NOT NULL,

  `points` INT NOT NULL DEFAULT 0,

  `annual_spend` DOUBLE NOT NULL DEFAULT 0,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_memberships_user_id` (`user_id`),

  KEY `ix_memberships_user_id` (`user_id`),

  CONSTRAINT `fk_memberships_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Feedback

-- ----------------------------

CREATE TABLE `feedback` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `user_id` INT NOT NULL,

  `rating` INT NOT NULL,

  `comment` TEXT NOT NULL,

  `photos_json` TEXT NULL,

  `is_public` TINYINT(1) NOT NULL DEFAULT 1,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_feedback_order_id` (`order_id`),

  KEY `ix_feedback_order_id` (`order_id`),

  KEY `ix_feedback_user_id` (`user_id`),

  CONSTRAINT `fk_feedback_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_feedback_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Membership tiers & ledger

-- ----------------------------

DROP TABLE IF EXISTS `membership_ledger`;

DROP TABLE IF EXISTS `membership_tiers`;



CREATE TABLE `membership_tiers` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `code` VARCHAR(32) NOT NULL,

  `name` VARCHAR(64) NOT NULL,

  `level` INT NOT NULL,

  `quarter_spend_threshold` DOUBLE NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_membership_tiers_code` (`code`),

  KEY `ix_membership_tiers_level` (`level`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



INSERT INTO `membership_tiers` (`code`, `name`, `level`, `quarter_spend_threshold`)

VALUES

('tier_1', '青铜会员', 1, 100),

('tier_2', '白银会员', 2, 300),

('tier_3', '黄金会员', 3, 500),

('tier_4', '铂金会员', 4, 1000),

('tier_5', '钻石会员', 5, 5000)

ON DUPLICATE KEY UPDATE

  `name` = VALUES(`name`),

  `level` = VALUES(`level`),

  `quarter_spend_threshold` = VALUES(`quarter_spend_threshold`);



CREATE TABLE `membership_ledger` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `user_id` INT NOT NULL,

  `order_id` INT NOT NULL,

  `points_change` INT NOT NULL,

  `spend_amount` DOUBLE NOT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_membership_ledger_order` (`order_id`),

  KEY `ix_membership_ledger_user_id` (`user_id`),

  CONSTRAINT `fk_membership_ledger_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_membership_ledger_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Marketing campaigns & coupons

-- ----------------------------

DROP TABLE IF EXISTS `coupon_issues`;

DROP TABLE IF EXISTS `coupon_templates`;

DROP TABLE IF EXISTS `marketing_campaigns`;



CREATE TABLE `marketing_campaigns` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `name` VARCHAR(128) NOT NULL,

  `description` TEXT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'draft',

  `start_at` DATETIME(6) NULL,

  `end_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_marketing_campaigns_status` (`status`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `coupon_templates` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `code` VARCHAR(64) NOT NULL,

  `name` VARCHAR(128) NOT NULL,

  `coupon_type` VARCHAR(32) NOT NULL,

  `value` DOUBLE NOT NULL,

  `min_spend` DOUBLE NOT NULL DEFAULT 0,

  `max_discount` DOUBLE NULL,

  `total_limit` INT NULL,

  `per_user_limit` INT NULL,

  `issued_count` INT NOT NULL DEFAULT 0,

  `used_count` INT NOT NULL DEFAULT 0,

  `start_at` DATETIME(6) NULL,

  `end_at` DATETIME(6) NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'active',

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_coupon_templates_code` (`code`),

  KEY `ix_coupon_templates_status` (`status`)

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `coupon_issues` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `template_id` INT NOT NULL,

  `user_id` INT NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'unused',

  `issued_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `used_at` DATETIME(6) NULL,

  `expires_at` DATETIME(6) NULL,

  `order_id` INT NULL,

  PRIMARY KEY (`id`),

  KEY `ix_coupon_issues_template_id` (`template_id`),

  KEY `ix_coupon_issues_user_id` (`user_id`),

  KEY `ix_coupon_issues_status` (`status`),

  CONSTRAINT `fk_coupon_issues_template_id` FOREIGN KEY (`template_id`) REFERENCES `coupon_templates` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_coupon_issues_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



-- ----------------------------

-- Procurement

-- ----------------------------

DROP TABLE IF EXISTS `procurement_receipt_items`;

DROP TABLE IF EXISTS `procurement_receipts`;

DROP TABLE IF EXISTS `procurement_order_items`;

DROP TABLE IF EXISTS `procurement_orders`;

DROP TABLE IF EXISTS `procurement_request_items`;

DROP TABLE IF EXISTS `procurement_requests`;

DROP TABLE IF EXISTS `procurement_alerts`;

DROP TABLE IF EXISTS `procurement_category_staff`;

DROP TABLE IF EXISTS `procurement_category_rules`;



CREATE TABLE `procurement_category_rules` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `category_code` VARCHAR(64) NOT NULL,

  `threshold` INT NOT NULL DEFAULT 0,

  `manager_id` INT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_procurement_category_rules_code` (`category_code`),

  CONSTRAINT `fk_procurement_category_rules_manager_id` FOREIGN KEY (`manager_id`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_category_staff` (

  `category_code` VARCHAR(64) NOT NULL,

  `admin_id` INT NOT NULL,

  PRIMARY KEY (`category_code`, `admin_id`),

  CONSTRAINT `fk_procurement_category_staff_admin_id` FOREIGN KEY (`admin_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_alerts` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `category_code` VARCHAR(64) NOT NULL,

  `product_id` INT NOT NULL,

  `current_stock` INT NOT NULL,

  `threshold` INT NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'pending',

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_procurement_alerts_status` (`status`),

  CONSTRAINT `fk_procurement_alerts_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_requests` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `request_no` VARCHAR(32) NOT NULL,

  `category_code` VARCHAR(64) NOT NULL,

  `requester_id` INT NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'pending',

  `remark` VARCHAR(255) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_procurement_requests_no` (`request_no`),

  KEY `ix_procurement_requests_status` (`status`),

  CONSTRAINT `fk_procurement_requests_requester_id` FOREIGN KEY (`requester_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_request_items` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `request_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `quantity` INT NOT NULL,

  PRIMARY KEY (`id`),

  KEY `ix_procurement_request_items_request_id` (`request_id`),

  CONSTRAINT `fk_procurement_request_items_request_id` FOREIGN KEY (`request_id`) REFERENCES `procurement_requests` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_orders` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_no` VARCHAR(32) NOT NULL,

  `request_id` INT NOT NULL,

  `category_code` VARCHAR(64) NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'pending',

  `approved_by` INT NULL,

  `approved_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_procurement_orders_no` (`order_no`),

  KEY `ix_procurement_orders_status` (`status`),

  CONSTRAINT `fk_procurement_orders_request_id` FOREIGN KEY (`request_id`) REFERENCES `procurement_requests` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_procurement_orders_approved_by` FOREIGN KEY (`approved_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_order_items` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `quantity` INT NOT NULL,

  PRIMARY KEY (`id`),

  KEY `ix_procurement_order_items_order_id` (`order_id`),

  CONSTRAINT `fk_procurement_order_items_order_id` FOREIGN KEY (`order_id`) REFERENCES `procurement_orders` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_receipts` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `order_id` INT NOT NULL,

  `delivery_point_id` INT NULL,

  `received_by` INT NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'pending',

  `verified_by` INT NULL,

  `verified_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_procurement_receipts_status` (`status`),

  KEY `ix_procurement_receipts_delivery_point_id` (`delivery_point_id`),

  CONSTRAINT `fk_procurement_receipts_order_id` FOREIGN KEY (`order_id`) REFERENCES `procurement_orders` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_procurement_receipts_received_by` FOREIGN KEY (`received_by`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE,

  CONSTRAINT `fk_procurement_receipts_verified_by` FOREIGN KEY (`verified_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `procurement_receipt_items` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `receipt_id` INT NOT NULL,

  `product_id` INT NOT NULL,

  `expected_qty` INT NOT NULL,

  `actual_qty` INT NOT NULL,

  PRIMARY KEY (`id`),

  KEY `ix_procurement_receipt_items_receipt_id` (`receipt_id`),

  CONSTRAINT `fk_procurement_receipt_items_receipt_id` FOREIGN KEY (`receipt_id`) REFERENCES `procurement_receipts` (`id`) ON DELETE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



DROP TABLE IF EXISTS `finance_reconciliations`;

DROP TABLE IF EXISTS `finance_entries`;



CREATE TABLE `finance_entries` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `entry_type` VARCHAR(16) NOT NULL,

  `source_type` VARCHAR(32) NULL,

  `source_id` INT NULL,

  `amount` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `occurred_at` DATETIME(6) NOT NULL,

  `notes` VARCHAR(255) NULL,

  `created_by` INT NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  KEY `ix_finance_entries_type` (`entry_type`),

  KEY `ix_finance_entries_occurred_at` (`occurred_at`),

  CONSTRAINT `fk_finance_entries_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



CREATE TABLE `finance_reconciliations` (

  `id` INT NOT NULL AUTO_INCREMENT,

  `period_start` DATE NOT NULL,

  `period_end` DATE NOT NULL,

  `status` VARCHAR(16) NOT NULL DEFAULT 'open',

  `income_total` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `cost_total` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `adjustment_total` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `profit_total` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `discrepancy_total` DECIMAL(12,2) NOT NULL DEFAULT 0.00,

  `notes` VARCHAR(255) NULL,

  `created_by` INT NULL,

  `closed_by` INT NULL,

  `closed_at` DATETIME(6) NULL,

  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),

  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),

  PRIMARY KEY (`id`),

  UNIQUE KEY `uq_finance_reconciliations_period` (`period_start`, `period_end`),

  KEY `ix_finance_reconciliations_status` (`status`),

  CONSTRAINT `fk_finance_reconciliations_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL,

  CONSTRAINT `fk_finance_reconciliations_closed_by` FOREIGN KEY (`closed_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL

) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;



SET FOREIGN_KEY_CHECKS = 1;





