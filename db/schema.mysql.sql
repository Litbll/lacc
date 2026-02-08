-- Low-Altitude Cold-Chain Logistics Platform
-- MySQL 8.0+ schema (utf8mb4)
--
-- 使用方式：
-- 1) 创建数据库并导入本文件（建议用客户端执行）
-- 2) 在后端 `.env` 配置 DATABASE_URL 指向该库
--
-- 默认管理端账号（可自行修改/删除）：
-- username=admin
-- password=123456

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Admin accounts
-- ----------------------------
DROP TABLE IF EXISTS `admin_accounts`;
CREATE TABLE `admin_accounts` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(64) NOT NULL,
  `display_name` VARCHAR(64) NOT NULL DEFAULT '管理员',
  `role` VARCHAR(32) NOT NULL DEFAULT 'admin',
  `hashed_password` VARCHAR(255) NOT NULL,
  `is_active` TINYINT(1) NOT NULL DEFAULT 1,
  `last_login_at` DATETIME(6) NULL,
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_admin_accounts_username` (`username`),
  KEY `ix_admin_accounts_username` (`username`)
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

CREATE TABLE `addresses` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `user_id` INT NOT NULL,
  `name` VARCHAR(64) NOT NULL,
  `phone` VARCHAR(32) NOT NULL,
  `city` VARCHAR(64) NOT NULL,
  `district` VARCHAR(64) NOT NULL,
  `detail` VARCHAR(255) NOT NULL,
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
DROP TABLE IF EXISTS `products`;
CREATE TABLE `products` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(128) NOT NULL,
  `category` VARCHAR(64) NOT NULL,
  `price` DOUBLE NOT NULL,
  `stock` INT NOT NULL,
  `cold_chain_type` VARCHAR(16) NOT NULL,
  `rating` DOUBLE NOT NULL DEFAULT 0,
  `sales` INT NOT NULL DEFAULT 0,
  `description` TEXT NOT NULL,
  `image_url` VARCHAR(255) NULL,
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_products_name` (`name`),
  KEY `ix_products_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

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
  KEY `ix_drones_drone_code` (`drone_code`),
  KEY `ix_drones_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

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
  `flow_type` VARCHAR(16) NOT NULL,
  `quantity` INT NOT NULL,
  `source_order_id` INT NULL,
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
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_orders_order_no` (`order_no`),
  KEY `ix_orders_order_no` (`order_no`),
  KEY `ix_orders_user_id` (`user_id`),
  KEY `ix_orders_drone_id` (`drone_id`),
  KEY `ix_orders_origin_delivery_point_id` (`origin_delivery_point_id`),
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
  `tier` VARCHAR(16) NOT NULL,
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
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_feedback_order_id` (`order_id`),
  KEY `ix_feedback_order_id` (`order_id`),
  KEY `ix_feedback_user_id` (`user_id`),
  CONSTRAINT `fk_feedback_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_feedback_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
