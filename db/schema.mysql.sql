
-- Low-Altitude Cold-Chain Logistics Platform
-- MySQL 8.0+ schema (utf8mb4)
--
-- 浣跨敤鏂瑰紡锛?
-- 1) 鍒涘缓鏁版嵁搴撳苟瀵煎叆鏈枃浠讹紙寤鸿鐢ㄥ鎴风鎵ц锛?
-- 2) 鍦ㄥ悗绔?`.env` 閰嶇疆 DATABASE_URL 鎸囧悜璇ュ簱
--
-- 榛樿绠＄悊绔处鍙凤紙鍙嚜琛屼慨鏀?鍒犻櫎锛夛細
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
('甯傚満閮?), ('閲囪喘閮?), ('璐㈠姟閮?), ('閰嶉€佺鐞嗛儴'), ('浠撳偍閮?), ('鎶€鏈儴')
ON DUPLICATE KEY UPDATE `name` = VALUES(`name`);

-- ----------------------------
-- Admin accounts (employees)
-- ----------------------------
DROP TABLE IF EXISTS `admin_accounts`;
CREATE TABLE `admin_accounts` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(64) NOT NULL,
  `display_name` VARCHAR(64) NOT NULL DEFAULT '绠＄悊鍛?,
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
('admin', '绯荤粺绠＄悊鍛?, 'admin', 'pbkdf2_sha256$210000$_98vpJ3r0iiU-NUHi-8kZA$GVkWdMOLamKzh8uaQBTisnfhb2BD7um08Y8-AA9I6V0', 1)
ON DUPLICATE KEY UPDATE
  `display_name` = VALUES(`display_name`),
  `role` = VALUES(`role`),
  `hashed_password` = VALUES(`hashed_password`),
  `is_active` = VALUES(`is_active`);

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
('super_admin', '瓒呯骇绠＄悊鍛?, '鎷ユ湁鍏ㄩ儴鏉冮檺', 1),
('market_manager', '甯傚満閮ㄧ粡鐞?, '甯傚満閮ㄨ礋璐ｄ汉锛屽彲绠＄悊鏈儴闂ㄥ憳宸ヤ笌娲诲姩', 1),
('market_staff', '甯傚満閮ㄥ憳宸?, '璐熻矗娲诲姩鎵ц銆佷笂鏂扮瓑', 1),
('procurement_manager', '閲囪喘閮ㄧ粡鐞?, '閲囪喘璐熻矗浜猴紝鍙鎵归噰璐?, 1),
('procurement_staff', '閲囪喘閮ㄥ憳宸?, '璐熻矗閲囪喘鎵ц', 1),
('finance_manager', '璐㈠姟閮ㄧ粡鐞?, '璐㈠姟璐熻矗浜猴紝鍙煡鐪嬩笌瀵煎嚭璐㈠姟鎶ヨ〃', 1),
('finance_staff', '璐㈠姟閮ㄥ憳宸?, '璐熻矗瀵硅处涓庢棩甯歌储鍔″鐞?, 1),
('delivery_manager', '閰嶉€佺鐞嗛儴涓荤', '閰嶉€佽礋璐ｄ汉锛屽彲璋冨害鏃犱汉鏈轰笌閰嶉€佷换鍔?, 1),
('delivery_staff', '閰嶉€佽皟搴﹀憳', '璐熻矗娲惧崟涓庡紓甯稿鐞?, 1),
('warehouse_manager', '浠撳偍绠＄悊鍛?, '璐熻矗鍏ュ簱/鍑哄簱/鐩樼偣', 1)
ON DUPLICATE KEY UPDATE
  `name` = VALUES(`name`),
  `description` = VALUES(`description`),
  `is_system` = VALUES(`is_system`);

INSERT INTO `permissions` (`code`, `name`, `description`)
VALUES
('dashboard:read', '鏌ョ湅浠〃鐩?, '鏌ョ湅杩愯惀鏍稿績鎸囨爣'),
('system:rbac:read', '鏌ョ湅瑙掕壊鏉冮檺', '鏌ョ湅瑙掕壊/鏉冮檺/鍒嗛厤鍏崇郴'),
('system:rbac:write', '绠＄悊瑙掕壊鏉冮檺', '鍒涘缓/缂栬緫/鍒犻櫎瑙掕壊涓庢潈闄愬垎閰?),
('system:employee:manage', '绠＄悊鍛樺伐', '鍒涘缓/缂栬緫/绂佺敤鍛樺伐璐﹀彿'),
('system:consumer:manage', '绠＄悊娑堣垂鑰?, '鏌ョ湅/绂佺敤/閲嶇疆娑堣垂鑰呰处鍙?),
('product:read', '鏌ョ湅鍟嗗搧', '鍟嗗搧鍒楄〃涓庤鎯?),
('product:create', '鏂板鍟嗗搧', '鍒涘缓鍟嗗搧'),
('product:update', '缂栬緫鍟嗗搧', '缂栬緫鍟嗗搧淇℃伅'),
('product:delete', '鍒犻櫎鍟嗗搧', '鍒犻櫎鍟嗗搧'),
('product:import', '鎵归噺瀵煎叆鍟嗗搧', '瀵煎叆鍟嗗搧鏁版嵁'),
('product-category:manage', '鍒嗙被绠＄悊', '缁存姢鍟嗗搧鍒嗙被'),
('inventory:read', '鏌ョ湅搴撳瓨', '鏌ョ湅搴撳瓨涓庡簱瀛樻祦姘?),
('inventory:adjust', '璋冩暣搴撳瓨', '鍏ュ簱/鍑哄簱/搴撳瓨璋冩暣'),
('order:read', '鏌ョ湅璁㈠崟', '璁㈠崟鍒楄〃涓庤鎯?),
('order:dispatch', '娲惧崟閰嶉€?, '璁㈠崟娲惧崟/鍒嗛厤鏃犱汉鏈?),
('order:status', '鏇存柊璁㈠崟鐘舵€?, '鏇存柊璁㈠崟鐘舵€?),
('order:address', '淇敼璁㈠崟鍦板潃', '璁㈠崟鍦板潃璋冩暣涓庢敼娲?),
('delivery-point:manage', '閰嶉€佺偣绠＄悊', '閰嶉€佺偣缁存姢'),
('drone:read', '鏌ョ湅鏃犱汉鏈?, '鏌ョ湅鏃犱汉鏈轰笌鐩戞帶'),
('drone:create', '鏂板鏃犱汉鏈?, '鏂板鏃犱汉鏈?),
('drone:update', '缂栬緫鏃犱汉鏈?, '缂栬緫鏃犱汉鏈?),
('alert:read', '鏌ョ湅鍛婅', '鍐烽摼鍛婅涓庣郴缁熸彁閱?),
('marketing:campaign:manage', '娲诲姩绠＄悊', '娲诲姩鍒涘缓涓庣淮鎶?),
('marketing:coupon:manage', '浼樻儬鍒哥鐞?, '浼樻儬鍒告ā鏉跨淮鎶?),
('marketing:coupon:issue', '鍙戞斁浼樻儬鍒?, '浼樻儬鍒稿彂鏀句笌鏍搁攢'),
('membership:read', '鏌ョ湅浼氬憳', '鏌ョ湅浼氬憳绛夌骇涓庣Н鍒?),
('feedback:read', '评价查看', '查看商品评价与反馈'),
('procurement:rule:manage', '閲囪喘瑙勫垯绠＄悊', '闃堝€间笌璐熻矗浜鸿缃?),
('procurement:alert:read', '閲囪喘鎻愰啋', '閲囪喘鎻愰啋鏌ョ湅涓庡鐞?),
('procurement:request:create', '閲囪喘鐢宠', '鍒涘缓閲囪喘鐢宠'),
('procurement:request:approve', '閲囪喘鐢宠瀹℃壒', '瀹℃牳閲囪喘鐢宠'),
('procurement:order:manage', '閲囪喘鍗曠鐞?, '閲囪喘鍗曞垱寤轰笌鏇存柊'),
('procurement:order:approve', '閲囪喘鍗曞鎵?, '瀹℃壒閲囪喘鍗?),
('procurement:receipt:verify', '鍏ュ簱鏍搁獙', '鍏ュ簱鍗曟瘮瀵逛笌鏍搁獙'),
('finance:read', '璐㈠姟鏌ョ湅', '鏌ョ湅鏀跺叆/鎴愭湰/鎶ヨ〃'),
('finance:manage', '璐㈠姟绠＄悊', '鏀跺叆鎴愭湰/鍒╂鼎鎶ヨ〃/瀵硅处'),
('delivery:manage', '閰嶉€佺鐞?, '鏃犱汉鏈?閰嶉€佷换鍔?鍐烽摼鐩戞帶'),
('warehouse:manage', '浠撳偍绠＄悊', '搴撳瓨/鍏ュ簱/鍑哄簱/娴佹按'),
('market:manage', '甯傚満绠＄悊', '娲诲姩/浼樻儬鍒?浼氬憳/涓婃柊绛?)
ON DUPLICATE KEY UPDATE
  `name` = VALUES(`name`),
  `description` = VALUES(`description`);

-- 瓒呯骇绠＄悊鍛橈細鍏ㄩ噺鏉冮檺
INSERT IGNORE INTO `role_permissions` (`role_id`, `permission_id`)
SELECT r.id, p.id
FROM roles r, permissions p
WHERE r.code = 'super_admin';

-- 榛樿鎶?admin 璐﹀彿缁戝畾涓鸿秴绾х鐞嗗憳锛堣嫢宸插瓨鍦ㄥ垯蹇界暐锛?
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

-- 鐢ㄦ埛鎵╁睍淇℃伅锛堝ご鍍忕瓑锛岄伩鍏嶉绻佹敼 users 琛級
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
('fruit', '姘存灉', '鏂伴矞姘存灉涓庢灉鍒?, 1, 10),
('seafood', '娴烽矞', '娴烽矞姘翠骇涓庡喎閾炬捣浜?, 1, 20),
('dairy', '涔冲埗鍝?, '鐗涘ザ/閰稿ザ/濂堕叒', 1, 30),
('meat', '鑲夌被', '绂界暅鑲変笌鍐峰喕鑲夊埗鍝?, 1, 40)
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
  `stock` INT NOT NULL,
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
  `name`, `category`, `price`, `stock`, `cold_chain_type`, `rating`, `sales`, `sales_amount`, `description`, `image_url`
)
VALUES
('鏅哄埄杞﹀帢瀛?2kg', 'fruit', 169.00, 320, 'cold', 4.8, 120, 20280.0, '鏂伴矞鐩磋揪锛岄€傚悎绀艰禒涓庡搴垎浜?, NULL),
('闃虫緞婀栧ぇ闂歌煿 8鍙', 'seafood', 268.00, 120, 'cold', 4.7, 86, 23048.0, '椴滄椿淇濋矞锛屽喎閾剧洿閫?, NULL),
('涓夋枃楸煎埡韬?500g', 'seafood', 128.00, 210, 'cold', 4.6, 98, 12544.0, '娣辨捣鍘熷垏锛屽喎閾鹃攣椴?, NULL),
('瀹変匠绾墰濂?12鐩?, 'dairy', 58.00, 500, 'normal', 4.5, 220, 12760.0, '鏃ュ父瀹跺涵琛ョ粰', NULL),
('杩涘彛榛勬补 250g', 'dairy', 32.50, 260, 'cold', 4.4, 75, 2437.5, '鐑樼剻甯稿', NULL),
('榛戠尓浜旇姳鑲?1kg', 'meat', 68.00, 180, 'cold', 4.6, 140, 9520.0, '鑲夎川缁嗗锛岄€傚悎鐓庣倰鐐栫叜', NULL),
('鐗涙帓缁勫悎 1kg', 'meat', 158.00, 140, 'frozen', 4.7, 112, 17696.0, '鍘熷垏鐗涙帓缁勫悎', NULL),
('鑽夎帗绀肩洅 1.5kg', 'fruit', 99.00, 260, 'cold', 4.5, 95, 9405.0, '棰楃矑楗辨弧锛岄鐢滃姹?, NULL);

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
('tier_1', '新星会员', 1, 100),
('tier_2', '银卡会员', 2, 300),
('tier_3', '金卡会员', 3, 500),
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

SET FOREIGN_KEY_CHECKS = 1;


