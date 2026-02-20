SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `email` varchar(128) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `hashed_password` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_users_phone` (`phone`),
  UNIQUE KEY `uq_users_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `users` WRITE;
INSERT INTO `users` VALUES (1,'娴庡崡鑰佺帇','13812345678','wang@jinan.com','pbkdf2_sha256$210000$sample_hash',1,'2026-02-19 12:28:54.326688','2026-02-19 12:28:54.326688'),(2,'鍘嗕笅灏忔潕','13987654321','li@jinan.com','pbkdf2_sha256$210000$sample_hash',1,'2026-02-19 12:28:54.326688','2026-02-19 12:28:54.326688'),(3,'user1','13000000001',NULL,'pbkdf2_sha256$210000$VRMIXL98dVBc8tNW-o5VAg$ZIHu6jm7XnwhS2lASDsCegbmsuPB2li5xzGGdT7mWcE',1,'2026-02-19 16:34:03.795433','2026-02-19 16:34:03.795433');
UNLOCK TABLES;DROP TABLE IF EXISTS `addresses`;
CREATE TABLE `addresses` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `phone` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `province` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `city` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `district` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `detail` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `tag` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `lat` double NOT NULL,
  `lng` double NOT NULL,
  `is_default` char(1) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'N',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_addresses_user_id` (`user_id`),
  CONSTRAINT `fk_addresses_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `addresses` WRITE;
INSERT INTO `addresses` VALUES (1,1,'鑰佺帇','13812345678','灞变笢鐪?,'娴庡崡甯?,'鍘嗗煄鍖?,'鍗庡北琛楅亾寰℃櫙鍙板皬鍖?,'瀹?,36.721,117.072,'Y','2026-02-19 12:28:54.327240','2026-02-19 12:28:54.327240'),(2,2,'灏忔潕','13987654321','灞变笢鐪?,'娴庡崡甯?,'鍘嗕笅鍖?,'娉烘簮澶ц缈＄繝澶栨哗','瀹?,36.6605,117.028,'Y','2026-02-19 12:28:54.327240','2026-02-19 12:28:54.327240'),(3,3,'user1','13000000001','灞变笢鐪?,'娴庡崡甯?,'鍘嗕笅鍖?,'灞变笢澶у','',22.5431,114.0579,'N','2026-02-19 16:46:06.737797','2026-02-19 16:46:06.737800');
UNLOCK TABLES;
DROP TABLE IF EXISTS `departments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `departments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `parent_id` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_departments_name` (`name`),
  KEY `ix_departments_parent_id` (`parent_id`),
  CONSTRAINT `fk_departments_parent_id` FOREIGN KEY (`parent_id`) REFERENCES `departments` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `departments`
--
LOCK TABLES `departments` WRITE;
/*!40000 ALTER TABLE `departments` DISABLE KEYS */;
INSERT INTO `departments` VALUES (1,'甯傚満閮?,NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850'),(2,'閲囪喘閮?,NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850'),(3,'璐㈠姟閮?,NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850'),(4,'閰嶉€佺鐞嗛儴',NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850'),(5,'浠撳偍閮?,NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850'),(6,'鎶€鏈儴',NULL,'2026-02-19 12:28:54.317850','2026-02-19 12:28:54.317850');
/*!40000 ALTER TABLE `departments` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `drone_telemetry`
--
DROP TABLE IF EXISTS `admin_accounts`;
CREATE TABLE `admin_accounts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `display_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '绠＄悊鍛?,
  `role` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'admin',
  `department_id` int DEFAULT NULL,
  `supervisor_id` int DEFAULT NULL,
  `hashed_password` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `last_login_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_admin_accounts_username` (`username`),
  KEY `ix_admin_accounts_username` (`username`),
  KEY `ix_admin_accounts_department_id` (`department_id`),
  KEY `ix_admin_accounts_supervisor_id` (`supervisor_id`),
  CONSTRAINT `fk_admin_accounts_department_id` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_admin_accounts_supervisor_id` FOREIGN KEY (`supervisor_id`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `admin_accounts`
--
LOCK TABLES `admin_accounts` WRITE;
/*!40000 ALTER TABLE `admin_accounts` DISABLE KEYS */;
INSERT INTO `admin_accounts` VALUES (1,'admin','绯荤粺绠＄悊鍛?,'admin',NULL,NULL,'pbkdf2_sha256$210000$_98vpJ3r0iiU-NUHi-8kZA$GVkWdMOLamKzh8uaQBTisnfhb2BD7um08Y8-AA9I6V0',1,'2026-02-19 16:58:51.335294','2026-02-19 12:28:54.318738','2026-02-19 16:58:51.336142');
UNLOCK TABLES;
DROP TABLE IF EXISTS `roles`;
CREATE TABLE `roles` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `data_scope` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'all',
  `is_system` tinyint(1) NOT NULL DEFAULT '0',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_roles_code` (`code`),
  KEY `ix_roles_code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `roles` WRITE;
INSERT INTO `roles` VALUES (1,'super_admin','瓒呯骇绠＄悊鍛?,'鎷ユ湁鍏ㄩ儴鏉冮檺','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(2,'market_manager','甯傚満閮ㄧ粡鐞?,'甯傚満閮ㄨ礋璐ｄ汉锛屽彲绠＄悊鏈儴闂ㄥ憳宸ヤ笌娲诲姩','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(3,'market_staff','甯傚満閮ㄥ憳宸?,'璐熻矗娲诲姩鎵ц銆佷笂鏂扮瓑','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(4,'procurement_manager','閲囪喘閮ㄧ粡鐞?,'閲囪喘璐熻矗浜猴紝鍙鎵归噰璐敵璇?,'all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(5,'procurement_staff','閲囪喘閮ㄥ憳宸?,'璐熻矗閲囪喘鎵ц','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(6,'finance_manager','璐㈠姟閮ㄧ粡鐞?,'璐㈠姟璐熻矗浜猴紝鍙煡鐪嬩笌瀵煎嚭璐㈠姟鎶ヨ〃','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(7,'finance_staff','璐㈠姟閮ㄥ憳宸?,'璐熻矗瀵硅处涓庢棩甯歌储鍔″鐞?,'all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(8,'delivery_manager','閰嶉€佺鐞嗛儴涓荤','閰嶉€佽礋璐ｄ汉锛屽彲璋冨害鏃犱汉鏈轰笌閰嶉€佷换鍔?,'all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(9,'delivery_staff','閰嶉€佽皟搴﹀憳','璐熻矗娲惧崟涓庡紓甯稿鐞?,'all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497'),(10,'warehouse_manager','浠撳偍绠＄悊鍛?,'璐熻矗鍏ュ簱/鍑哄簱/鐩樼偣','all',1,'2026-02-19 12:28:54.319497','2026-02-19 12:28:54.319497');
UNLOCK TABLES;
DROP TABLE IF EXISTS `admin_account_roles`;
CREATE TABLE `admin_account_roles` (
  `admin_account_id` int NOT NULL,
  `role_id` int NOT NULL,
  PRIMARY KEY (`admin_account_id`,`role_id`),
  KEY `ix_admin_account_roles_role_id` (`role_id`),
  CONSTRAINT `fk_admin_account_roles_admin_account_id` FOREIGN KEY (`admin_account_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_admin_account_roles_role_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `admin_account_roles` WRITE;
INSERT INTO `admin_account_roles` VALUES (1,1);
UNLOCK TABLES;
DROP TABLE IF EXISTS `app_configs`;
CREATE TABLE `app_configs` (
  `id` int NOT NULL AUTO_INCREMENT,
  `config_key` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `payload_json` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_app_configs_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `app_configs` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `app_dicts`;
CREATE TABLE `app_dicts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `dict_key` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `items_json` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_app_dicts_key` (`dict_key`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `app_dicts` WRITE;
INSERT INTO `app_dicts` VALUES (1,'common_all','{\"value\": \"\", \"label\": \"鍏ㄩ儴\"}','2026-02-19 12:29:01.035183'),(2,'order_status','[{\"value\": \"created\", \"label\": \"宸插垱寤篭", \"tag\": \"info\"}, {\"value\": \"paid\", \"label\": \"宸叉敮浠榎", \"tag\": \"success\"}, {\"value\": \"dispatched\", \"label\": \"宸叉淳鍗昞", \"tag\": \"warning\"}, {\"value\": \"in_transit\", \"label\": \"閰嶉€佷腑\", \"tag\": \"warning\"}, {\"value\": \"delivered\", \"label\": \"宸查€佽揪\", \"tag\": \"success\"}, {\"value\": \"cancelled\", \"label\": \"宸插彇娑圽", \"tag\": \"danger\"}]','2026-02-19 12:29:01.035183'),(3,'order_status_filters','[{\"value\": \"\", \"label\": \"鍏ㄩ儴\"}, {\"value\": \"created\", \"label\": \"宸插垱寤篭", \"tag\": \"info\"}, {\"value\": \"paid\", \"label\": \"宸叉敮浠榎", \"tag\": \"success\"}, {\"value\": \"dispatched\", \"label\": \"宸叉淳鍗昞", \"tag\": \"warning\"}, {\"value\": \"in_transit\", \"label\": \"閰嶉€佷腑\", \"tag\": \"warning\"}, {\"value\": \"delivered\", \"label\": \"宸查€佽揪\", \"tag\": \"success\"}, {\"value\": \"cancelled\", \"label\": \"宸插彇娑圽", \"tag\": \"danger\"}]','2026-02-19 12:29:01.035183'),(4,'drone_status','[{\"value\": \"idle\", \"label\": \"寰呭懡\", \"tag\": \"info\"}, {\"value\": \"in_flight\", \"label\": \"鍦ㄩ\", \"tag\": \"success\"}, {\"value\": \"maintenance\", \"label\": \"缁存姢涓璡", \"tag\": \"warning\"}, {\"value\": \"offline\", \"label\": \"绂荤嚎\", \"tag\": \"danger\"}]','2026-02-19 12:29:01.035183'),(5,'delivery_point_status','[{\"value\": \"active\", \"label\": \"鍚敤\", \"tag\": \"success\"}, {\"value\": \"inactive\", \"label\": \"鍋滅敤\", \"tag\": \"info\"}]','2026-02-19 12:29:01.035183'),(6,'cold_chain_type','[{\"value\": \"normal\", \"label\": \"甯告俯\"}, {\"value\": \"cold\", \"label\": \"鍐疯棌\"}, {\"value\": \"frozen\", \"label\": \"鍐峰喕\"}]','2026-02-19 12:29:01.035183'),(7,'product_sort','[{\"value\": \"\", \"label\": \"榛樿\"}, {\"value\": \"price\", \"label\": \"浠锋牸\"}, {\"value\": \"sales\", \"label\": \"閿€閲廫"}, {\"value\": \"rating\", \"label\": \"璇勫垎\"}]','2026-02-19 12:29:01.035183'),(8,'role_data_scope','[{\"value\": \"all\", \"label\": \"鍏ㄥ眬\"}, {\"value\": \"department\", \"label\": \"鏈儴闂╘"}, {\"value\": \"self\", \"label\": \"浠呮湰浜篭"}]','2026-02-19 12:29:01.035183'),(9,'procurement_alert_status','[{\"value\": \"pending\", \"label\": \"寰呭鐞哱", \"tag\": \"warning\"}, {\"value\": \"acknowledged\", \"label\": \"宸茬‘璁", \"tag\": \"info\"}, {\"value\": \"requested\", \"label\": \"宸插彂璧烽噰璐璡", \"tag\": \"success\"}, {\"value\": \"resolved\", \"label\": \"宸茶В闄", \"tag\": \"success\"}]','2026-02-19 12:29:01.035183'),(10,'procurement_request_status','[{\"value\": \"pending\", \"label\": \"寰呭鏍竆", \"tag\": \"warning\"}, {\"value\": \"approved\", \"label\": \"宸查€氳繃\", \"tag\": \"success\"}, {\"value\": \"rejected\", \"label\": \"宸查┏鍥瀄", \"tag\": \"danger\"}]','2026-02-19 12:29:01.035183'),(11,'procurement_order_status','[{\"value\": \"pending\", \"label\": \"寰呭鎵筡", \"tag\": \"warning\"}, {\"value\": \"approved\", \"label\": \"宸插鎵筡", \"tag\": \"success\"}, {\"value\": \"ordered\", \"label\": \"閲囪喘涓璡", \"tag\": \"info\"}, {\"value\": \"received\", \"label\": \"宸插埌璐", \"tag\": \"success\"}]','2026-02-19 12:29:01.035183'),(12,'procurement_receipt_status','[{\"value\": \"pending\", \"label\": \"寰呮牳楠孿", \"tag\": \"warning\"}, {\"value\": \"verified\", \"label\": \"宸叉牳楠孿", \"tag\": \"success\"}, {\"value\": \"rejected\", \"label\": \"宸查┏鍥瀄", \"tag\": \"danger\"}]','2026-02-19 12:29:01.035183'),(13,'coupon_type','[{\"value\": \"amount\", \"label\": \"婊″噺鍒竆"}, {\"value\": \"discount\", \"label\": \"鎶樻墸鍒竆"}, {\"value\": \"shipping\", \"label\": \"杩愯垂鍒竆"}]','2026-02-19 12:29:01.035183'),(14,'coupon_status','[{\"value\": \"active\", \"label\": \"鍚敤\"}, {\"value\": \"inactive\", \"label\": \"鍋滅敤\"}]','2026-02-19 12:29:01.035183'),(15,'coupon_issue_status','[{\"value\": \"unused\", \"label\": \"鏈娇鐢╘"}, {\"value\": \"used\", \"label\": \"宸蹭娇鐢╘"}, {\"value\": \"expired\", \"label\": \"宸茶繃鏈焅"}]','2026-02-19 12:29:01.035183'),(16,'campaign_status','[{\"value\": \"draft\", \"label\": \"鑽夌\"}, {\"value\": \"active\", \"label\": \"杩涜涓璡"}, {\"value\": \"ended\", \"label\": \"宸茬粨鏉焅"}]','2026-02-19 12:29:01.035183');
UNLOCK TABLES;
DROP TABLE IF EXISTS `appointment_slots`;
CREATE TABLE `appointment_slots` (
  `id` int NOT NULL AUTO_INCREMENT,
  `slot_date` date NOT NULL,
  `start_time` datetime(6) NOT NULL,
  `end_time` datetime(6) NOT NULL,
  `capacity` int NOT NULL,
  `remaining` int NOT NULL,
  `recommended` char(1) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'N',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_appointment_slots_slot` (`slot_date`,`start_time`,`end_time`),
  KEY `ix_appointment_slots_slot_date` (`slot_date`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `appointment_slots` WRITE;
INSERT INTO `appointment_slots` VALUES (1,'2026-02-20','2026-02-20 09:00:00.000000','2026-02-20 11:00:00.000000',20,19,'Y','2026-02-19 16:34:24.281772','2026-02-19 16:46:11.269421'),(2,'2026-02-20','2026-02-20 11:00:00.000000','2026-02-20 13:00:00.000000',20,20,'N','2026-02-19 16:34:24.281772','2026-02-19 16:34:24.281772'),(3,'2026-02-20','2026-02-20 13:00:00.000000','2026-02-20 15:00:00.000000',20,20,'N','2026-02-19 16:34:24.281772','2026-02-19 16:34:24.281772'),(4,'2026-02-20','2026-02-20 15:00:00.000000','2026-02-20 17:00:00.000000',20,20,'N','2026-02-19 16:34:24.281772','2026-02-19 16:34:24.281772'),(5,'2026-02-20','2026-02-20 17:00:00.000000','2026-02-20 19:00:00.000000',20,20,'N','2026-02-19 16:34:24.281772','2026-02-19 16:34:24.281772');
UNLOCK TABLES;
DROP TABLE IF EXISTS `carts`;
CREATE TABLE `carts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_carts_user_id` (`user_id`),
  CONSTRAINT `fk_carts_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `carts` WRITE;
INSERT INTO `carts` VALUES (1,3,'2026-02-19 16:34:20.427517','2026-02-19 16:34:20.427517');
UNLOCK TABLES;
DROP TABLE IF EXISTS `products`;
CREATE TABLE `products` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `price` double NOT NULL,
  `stock` int NOT NULL DEFAULT '0',
  `cold_chain_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `rating` double NOT NULL DEFAULT '0',
  `sales` int NOT NULL DEFAULT '0',
  `sales_amount` double NOT NULL DEFAULT '0',
  `description` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `image_url` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_products_name` (`name`),
  KEY `ix_products_category` (`category`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `products` WRITE;
INSERT INTO `products` VALUES (1,'鏅哄埄杞﹀帢瀛?2kg','fruit',169,320,'cold',4.8,120,20280,'5J绾х簿閫夊ぇ鏋滐紝鏋滆倝楗辨弧锛岀敎搴﹁秴楂?,'http://localhost:9000/lacc-public/products/2026/02/9d607f0b5098407f8217efea1d8dcd6a.jpg','2026-02-19 12:28:54.323376','2026-02-19 17:07:02.994034'),(2,'鑽夎帗绀肩洅 1.5kg','fruit',99,260,'cold',4.5,95,9405,'棰楃矑楗辨弧锛岄鐢滃姹?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(3,'娴峰崡閲戠厡鑺?5鏂?,'fruit',49.9,400,'normal',4.6,210,10479,'鏍戜笂鐔熸灉锛屾祿閮佹灉棣?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(4,'闃冲厜鐜懓闈掓彁 2鏂?,'fruit',79,180,'cold',4.7,130,10270,'鐢滃害18藲+锛屽啺绯栧彛鎰?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(5,'闃虫緞婀栧ぇ闂歌煿 8鍙','seafood',268,120,'cold',4.7,86,23048,'椴滄椿淇濋矞锛屽喎閾剧洿閫?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(6,'涓夋枃楸煎埡韬?500g','seafood',128,210,'cold',4.6,98,12544,'娣辨捣鍘熷垏锛屽喎閾鹃攣椴?,'http://localhost:9000/lacc-public/products/2026/02/25f16829b8bf40fd8fd13deeda87763d.jpg','2026-02-19 12:28:54.323376','2026-02-19 13:57:18.680220'),(7,'鍘勭摐澶氬皵鐧借櫨 2kg','seafood',138,150,'frozen',4.5,72,9936,'鎬ュ喕閿侀矞锛岃櫨鑲塓寮?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(8,'鍖楁捣閬撴墖璐濇煴 500g','seafood',89,100,'frozen',4.4,55,4895,'鍗抽鍒鸿韩绾э紝鐢樼敎椴滅編',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(9,'瀹変匠绾墰濂?12鐩?,'dairy',58,500,'normal',4.5,220,12760,'鏃ュ父瀹跺涵琛ョ粰',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(10,'杩涘彛榛勬补 250g','dairy',32.5,260,'cold',4.4,75,2437.5,'鐑樼剻甯稿','http://localhost:9000/lacc-public/products/2026/02/bd151c6b19b947a4adc8c1087c6f24e1.png','2026-02-19 12:28:54.323376','2026-02-19 13:57:33.897734'),(11,'鏄庢不椴滅墰涔?950ml','dairy',26.9,180,'cold',4.6,340,9146,'浣庢俯宸存皬鏉€鑿岋紝褰撴棩椴?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(12,'鍗″＋椴滈叒涔?6鏉','dairy',39.9,180,'cold',4.7,185,7381.5,'娴撶涓濇粦锛?娣诲姞钄楃硸',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(13,'榛戠尓浜旇姳鑲?1kg','meat',68,180,'cold',4.6,140,9520,'鑲夎川缁嗗锛岄€傚悎鐓庣倰鐐栫叜',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(14,'鐗涙帓缁勫悎 1kg','meat',158,140,'frozen',4.7,112,17696,'鍘熷垏瑗垮喎+鐪艰倝缁勫悎',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(15,'楦¤兏鑲?1kg','meat',35,300,'cold',4.4,200,7000,'楂樿泲鐧戒綆鑴傦紝鍋ヨ韩蹇呭',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(16,'鏈夋満灏忕暘鑼?500g','vegetable',19.9,350,'cold',4.5,280,5572,'閰哥敎鍙彛锛屽嵆椋熼浂椋熻敩',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(17,'瑗垮叞鑺?2棰楄','vegetable',12.8,400,'cold',4.3,165,2112,'鏂伴矞缈犵豢锛岀劘姘村嵆椋?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(18,'鍗冨眰铔嬬硶 6瀵?,'bakery',88,60,'cold',4.8,110,9680,'鑺掓灉鍗冨眰锛屾墜宸ュ埗浣?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(19,'鍖楁捣閬撳悙鍙?2琚?,'bakery',29.9,200,'normal',4.4,160,4784,'鏉捐蒋鎷変笣锛屾棭椁愰閫?,NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(22,'NFC椴滄Θ姗欐眮 1L','beverage',22.9,280,'cold',4.5,190,4351,'鏃犳坊鍔狅紝褰撳ぉ椴滄Θ',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376'),(23,'妞板瓙姘?6鐡惰','beverage',45,150,'cold',4.3,120,5400,'澶╃劧妞板瓙姘达紝0娣诲姞',NULL,'2026-02-19 12:28:54.323376','2026-02-19 12:28:54.323376');
UNLOCK TABLES;
DROP TABLE IF EXISTS `cart_items`;
CREATE TABLE `cart_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `cart_id` int NOT NULL,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_cart_items_cart_product` (`cart_id`,`product_id`),
  KEY `ix_cart_items_cart_id` (`cart_id`),
  KEY `ix_cart_items_product_id` (`product_id`),
  CONSTRAINT `fk_cart_items_cart_id` FOREIGN KEY (`cart_id`) REFERENCES `carts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_cart_items_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `cart_items` WRITE;
INSERT INTO `cart_items` VALUES (1,1,1,1,'2026-02-19 16:34:20.432522','2026-02-19 16:34:20.432522');
UNLOCK TABLES;
DROP TABLE IF EXISTS `delivery_points`;
CREATE TABLE `delivery_points` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL,
  `address` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `lat` double NOT NULL,
  `lng` double NOT NULL,
  `capacity` int NOT NULL DEFAULT '0',
  `temperature_min` double NOT NULL DEFAULT '0',
  `temperature_max` double NOT NULL DEFAULT '8',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'active',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_delivery_points_address` (`address`),
  KEY `ix_delivery_points_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `delivery_points` WRITE;
INSERT INTO `delivery_points` VALUES (1,'Delivery Point 1','Address 1',36.725,117.075,1000,-18,8,'active','2026-02-19 12:28:54.324973','2026-02-19 12:28:54.324973'),(2,'Delivery Point 2','Address 2',36.662,117.025,500,2,8,'active','2026-02-19 12:28:54.324973','2026-02-19 12:28:54.324973'),(3,'Delivery Point 3','Address 3',36.658,117.11,1500,-25,10,'active','2026-02-19 12:28:54.324973','2026-02-19 12:28:54.324973');
/*!40000 ALTER TABLE `delivery_points` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `departments`
--
DROP TABLE IF EXISTS `drones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `drones` (
  `id` int NOT NULL AUTO_INCREMENT,
  `drone_code` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `sn_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(24) COLLATE utf8mb4_unicode_ci NOT NULL,
  `battery_pct` int NOT NULL,
  `payload_capacity_kg` double NOT NULL,
  `lat` double DEFAULT NULL,
  `lng` double DEFAULT NULL,
  `altitude_m` double DEFAULT NULL,
  `speed_mps` double DEFAULT NULL,
  `last_seen_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_drones_drone_code` (`drone_code`),
  UNIQUE KEY `uq_drones_sn_code` (`sn_code`),
  KEY `ix_drones_drone_code` (`drone_code`),
  KEY `ix_drones_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `drones`
--
LOCK TABLES `drones` WRITE;
/*!40000 ALTER TABLE `drones` DISABLE KEYS */;
INSERT INTO `drones` VALUES (1,'DR-JINAN-001','SN-JINAN-0001','idle',95,2.5,36.662,117.025,0,0,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.324171','2026-02-19 12:28:54.324171'),(2,'DR-JINAN-002','SN-JINAN-0002','idle',88,3,36.671,117.055,0,0,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.324171','2026-02-19 12:28:54.324171'),(3,'DR-JINAN-003','SN-JINAN-0003','idle',76,2,36.658,117.11,0,0,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.324171','2026-02-19 12:28:54.324171'),(4,'DR-JINAN-004','SN-JINAN-0004','idle',37,1.8,36.72666715136418,117.15867193684957,120,12,'2026-02-19 14:08:10.725455','2026-02-19 12:28:54.324171','2026-02-19 14:08:10.725919'),(5,'DR-JINAN-005','SN-JINAN-0005','idle',82,2.2,36.725,117.075,0,0,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.324171','2026-02-19 12:28:54.324171'),(6,'DR-JINAN-006','SN-JINAN-0006','maintenance',25,2,36.665,117.03,0,0,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.324171','2026-02-19 12:28:54.324171');
/*!40000 ALTER TABLE `drones` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `feedback`
--
DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_no` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `user_id` int NOT NULL,
  `appointment_slot_id` int DEFAULT NULL,
  `drone_id` int DEFAULT NULL,
  `origin_delivery_point_id` int DEFAULT NULL,
  `status` varchar(24) COLLATE utf8mb4_unicode_ci NOT NULL,
  `cold_chain_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `payment_method` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `delivery_fee` double NOT NULL,
  `discount_amount` double NOT NULL DEFAULT '0',
  `coupon_issue_id` int DEFAULT NULL,
  `total_price` double NOT NULL,
  `notes` text COLLATE utf8mb4_unicode_ci,
  `eta_at` datetime(6) DEFAULT NULL,
  `ship_name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ship_phone` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ship_city` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ship_district` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ship_detail` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `ship_lat` double NOT NULL,
  `ship_lng` double NOT NULL,
  `confirmed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_orders_order_no` (`order_no`),
  KEY `ix_orders_order_no` (`order_no`),
  KEY `ix_orders_user_id` (`user_id`),
  KEY `ix_orders_drone_id` (`drone_id`),
  KEY `ix_orders_origin_delivery_point_id` (`origin_delivery_point_id`),
  KEY `ix_orders_coupon_issue_id` (`coupon_issue_id`),
  KEY `ix_orders_status` (`status`),
  KEY `fk_orders_appointment_slot_id` (`appointment_slot_id`),
  CONSTRAINT `fk_orders_appointment_slot_id` FOREIGN KEY (`appointment_slot_id`) REFERENCES `appointment_slots` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_orders_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_orders_origin_delivery_point_id` FOREIGN KEY (`origin_delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_orders_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `orders`
--
LOCK TABLES `orders` WRITE;
/*!40000 ALTER TABLE `orders` DISABLE KEYS */;
INSERT INTO `orders` VALUES (1,'ORD202602190001',1,NULL,NULL,NULL,'delivered','cold','wechat',15,0,NULL,184,NULL,NULL,'鑰佺帇','13812345678','娴庡崡甯?,'鍘嗗煄鍖?,'鍗庡北琛楅亾寰℃櫙鍙板皬鍖?,36.721,117.072,NULL,'2026-02-19 10:28:54.000000','2026-02-19 12:28:54.327746'),(2,'ORD202602190002',2,NULL,NULL,NULL,'pending','normal','alipay',10,0,NULL,109,NULL,NULL,'灏忔潕','13987654321','娴庡崡甯?,'鍘嗕笅鍖?,'娉烘簮澶ц缈＄繝澶栨哗',36.6605,117.028,NULL,'2026-02-19 12:28:54.000000','2026-02-19 12:28:54.327746'),(3,'MANUAL_4_1771508809',1,NULL,4,NULL,'delivered','none','offline',0,0,NULL,0,NULL,'2026-02-19 14:17:09.731234','Manual Mission','000000','N/A','N/A','Manual Target',36.775992,117.200634,NULL,'2026-02-19 13:46:49.869892','2026-02-19 14:08:10.724962'),(4,'202602191646118737',3,1,NULL,NULL,'cancelled','standard','online',15,0,NULL,184,'','2026-02-20 09:30:00.000000','user1','13000000001','娴庡崡甯?,'鍘嗕笅鍖?,'灞变笢澶у',22.5431,114.0579,NULL,'2026-02-19 16:46:11.273295','2026-02-19 17:07:02.995147');
UNLOCK TABLES;
DROP TABLE IF EXISTS `cold_chain_alerts`;
CREATE TABLE `cold_chain_alerts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `temperature_c` double NOT NULL,
  `min_temp` double NOT NULL,
  `max_temp` double NOT NULL,
  `message` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL,
  `resolved_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_cold_chain_alerts_order_id` (`order_id`),
  CONSTRAINT `fk_cold_chain_alerts_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=164 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `cold_chain_alerts` WRITE;
INSERT INTO `cold_chain_alerts` VALUES (1,3,9.65,0,8,'Temperature 9.65C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:46:53.466771','2026-02-19 13:46:53.466775'),(2,3,10.91,0,8,'Temperature 10.91C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:46:58.509557','2026-02-19 13:46:58.509561'),(3,3,11.98,0,8,'Temperature 11.98C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:03.531072','2026-02-19 13:47:03.531077'),(4,3,11.09,0,8,'Temperature 11.09C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:08.550293','2026-02-19 13:47:08.550295'),(5,3,10.45,0,8,'Temperature 10.45C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:13.568031','2026-02-19 13:47:13.568034'),(6,3,8.58,0,8,'Temperature 8.58C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:28.642029','2026-02-19 13:47:28.642031'),(7,3,11.58,0,8,'Temperature 11.58C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:43.692003','2026-02-19 13:47:43.692005'),(8,3,9.81,0,8,'Temperature 9.81C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:48.719171','2026-02-19 13:47:48.719173'),(9,3,11.45,0,8,'Temperature 11.45C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:47:53.732798','2026-02-19 13:47:53.732799'),(10,3,8.68,0,8,'Temperature 8.68C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:03.777721','2026-02-19 13:48:03.777723'),(11,3,9.1,0,8,'Temperature 9.1C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:08.796127','2026-02-19 13:48:08.796130'),(12,3,9.27,0,8,'Temperature 9.27C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:18.840666','2026-02-19 13:48:18.840669'),(13,3,10.71,0,8,'Temperature 10.71C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:28.881874','2026-02-19 13:48:28.881877'),(14,3,11.49,0,8,'Temperature 11.49C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:33.897113','2026-02-19 13:48:33.897116'),(15,3,9.48,0,8,'Temperature 9.48C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:38.922689','2026-02-19 13:48:38.922692'),(16,3,9.16,0,8,'Temperature 9.16C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:48:59.002020','2026-02-19 13:48:59.002022'),(17,3,10.82,0,8,'Temperature 10.82C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:09.043718','2026-02-19 13:49:09.043721'),(18,3,10.89,0,8,'Temperature 10.89C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:14.071257','2026-02-19 13:49:14.071260'),(19,3,10.4,0,8,'Temperature 10.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:19.085881','2026-02-19 13:49:19.085883'),(20,3,11.5,0,8,'Temperature 11.5C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:24.118021','2026-02-19 13:49:24.118023'),(21,3,8.26,0,8,'Temperature 8.26C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:29.148604','2026-02-19 13:49:29.148610'),(22,3,8.63,0,8,'Temperature 8.63C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:39.198026','2026-02-19 13:49:39.198028'),(23,3,11.2,0,8,'Temperature 11.2C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:44.226108','2026-02-19 13:49:44.226110'),(24,3,8.21,0,8,'Temperature 8.21C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:49:59.293264','2026-02-19 13:49:59.293266'),(25,3,10.77,0,8,'Temperature 10.77C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:09.334182','2026-02-19 13:50:09.334185'),(26,3,9.58,0,8,'Temperature 9.58C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:14.366113','2026-02-19 13:50:14.366115'),(27,3,10.3,0,8,'Temperature 10.3C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:24.395118','2026-02-19 13:50:24.395123'),(28,3,9.34,0,8,'Temperature 9.34C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:39.465654','2026-02-19 13:50:39.465657'),(29,3,8.78,0,8,'Temperature 8.78C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:44.491043','2026-02-19 13:50:44.491046'),(30,3,10.28,0,8,'Temperature 10.28C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:49.507601','2026-02-19 13:50:49.507603'),(31,3,10.43,0,8,'Temperature 10.43C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:54.534465','2026-02-19 13:50:54.534467'),(32,3,10.64,0,8,'Temperature 10.64C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:50:59.567252','2026-02-19 13:50:59.567256'),(33,3,11.97,0,8,'Temperature 11.97C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:51:04.595435','2026-02-19 13:51:04.595439'),(34,3,9.31,0,8,'Temperature 9.31C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:51:34.728385','2026-02-19 13:51:34.728387'),(35,3,9.33,0,8,'Temperature 9.33C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:51:54.809625','2026-02-19 13:51:54.809627'),(36,3,9.64,0,8,'Temperature 9.64C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:51:59.834121','2026-02-19 13:51:59.834123'),(37,3,11.42,0,8,'Temperature 11.42C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:09.874880','2026-02-19 13:52:09.874882'),(38,3,11.39,0,8,'Temperature 11.39C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:19.914408','2026-02-19 13:52:19.914410'),(39,3,11.36,0,8,'Temperature 11.36C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:29.964782','2026-02-19 13:52:29.964784'),(40,3,8.11,0,8,'Temperature 8.11C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:34.980684','2026-02-19 13:52:34.980688'),(41,3,11.4,0,8,'Temperature 11.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:40.007549','2026-02-19 13:52:40.007551'),(42,3,11.35,0,8,'Temperature 11.35C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:45.044279','2026-02-19 13:52:45.044285'),(43,3,11.25,0,8,'Temperature 11.25C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:52:50.060944','2026-02-19 13:52:50.060947'),(44,3,10.34,0,8,'Temperature 10.34C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:00.107301','2026-02-19 13:53:00.107304'),(45,3,11.84,0,8,'Temperature 11.84C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:05.130209','2026-02-19 13:53:05.130215'),(46,3,8.15,0,8,'Temperature 8.15C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:10.160220','2026-02-19 13:53:10.160223'),(47,3,8.96,0,8,'Temperature 8.96C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:30.240644','2026-02-19 13:53:30.240647'),(48,3,11.55,0,8,'Temperature 11.55C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:40.294604','2026-02-19 13:53:40.294606'),(49,3,11.23,0,8,'Temperature 11.23C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:45.321910','2026-02-19 13:53:45.321911'),(50,3,10.77,0,8,'Temperature 10.77C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:50.338389','2026-02-19 13:53:50.338392'),(51,3,8.61,0,8,'Temperature 8.61C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:53:55.364306','2026-02-19 13:53:55.364308'),(52,3,10.18,0,8,'Temperature 10.18C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:00.394796','2026-02-19 13:54:00.394799'),(53,3,11.08,0,8,'Temperature 11.08C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:10.442551','2026-02-19 13:54:10.442554'),(54,3,11.94,0,8,'Temperature 11.94C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:15.470644','2026-02-19 13:54:15.470647'),(55,3,8.4,0,8,'Temperature 8.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:20.485136','2026-02-19 13:54:20.485138'),(56,3,10.8,0,8,'Temperature 10.8C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:25.503056','2026-02-19 13:54:25.503058'),(57,3,10.74,0,8,'Temperature 10.74C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:30.529787','2026-02-19 13:54:30.529791'),(58,3,9.47,0,8,'Temperature 9.47C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:40.586459','2026-02-19 13:54:40.586461'),(59,3,9.41,0,8,'Temperature 9.41C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:50.635377','2026-02-19 13:54:50.635381'),(60,3,9.19,0,8,'Temperature 9.19C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:54:55.667760','2026-02-19 13:54:55.667762'),(61,3,8.35,0,8,'Temperature 8.35C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:00.691466','2026-02-19 13:55:00.691468'),(62,3,10.5,0,8,'Temperature 10.5C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:05.713740','2026-02-19 13:55:05.713746'),(63,3,11.86,0,8,'Temperature 11.86C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:26.040825','2026-02-19 13:55:26.040827'),(64,3,11.39,0,8,'Temperature 11.39C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:31.061404','2026-02-19 13:55:31.061408'),(65,3,8.54,0,8,'Temperature 8.54C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:36.096745','2026-02-19 13:55:36.096747'),(66,3,11.16,0,8,'Temperature 11.16C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:41.114317','2026-02-19 13:55:41.114319'),(67,3,9.03,0,8,'Temperature 9.03C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:46.146129','2026-02-19 13:55:46.146131'),(68,3,8.46,0,8,'Temperature 8.46C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:55:56.174843','2026-02-19 13:55:56.174845'),(69,3,11.26,0,8,'Temperature 11.26C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:06.234021','2026-02-19 13:56:06.234023'),(70,3,9.95,0,8,'Temperature 9.95C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:11.260288','2026-02-19 13:56:11.260290'),(71,3,11.67,0,8,'Temperature 11.67C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:16.288281','2026-02-19 13:56:16.288283'),(72,3,8.2,0,8,'Temperature 8.2C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:21.316188','2026-02-19 13:56:21.316192'),(73,3,9.31,0,8,'Temperature 9.31C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:26.344283','2026-02-19 13:56:26.344285'),(74,3,9.9,0,8,'Temperature 9.9C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:36.399244','2026-02-19 13:56:36.399249'),(75,3,10.35,0,8,'Temperature 10.35C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:41.415335','2026-02-19 13:56:41.415337'),(76,3,9,0,8,'Temperature 9.0C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:46.432822','2026-02-19 13:56:46.432825'),(77,3,8.62,0,8,'Temperature 8.62C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:56:56.496207','2026-02-19 13:56:56.496209'),(78,3,10.69,0,8,'Temperature 10.69C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:01.506651','2026-02-19 13:57:01.506652'),(79,3,11.41,0,8,'Temperature 11.41C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:06.534576','2026-02-19 13:57:06.534581'),(80,3,10.37,0,8,'Temperature 10.37C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:11.551061','2026-02-19 13:57:11.551065'),(81,3,11.83,0,8,'Temperature 11.83C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:16.569903','2026-02-19 13:57:16.569905'),(82,3,11.32,0,8,'Temperature 11.32C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:21.582485','2026-02-19 13:57:21.582487'),(83,3,9.47,0,8,'Temperature 9.47C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:26.599543','2026-02-19 13:57:26.599546'),(84,3,8.03,0,8,'Temperature 8.03C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:36.668725','2026-02-19 13:57:36.668727'),(85,3,11.66,0,8,'Temperature 11.66C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:41.681723','2026-02-19 13:57:41.681725'),(86,3,11.86,0,8,'Temperature 11.86C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:46.712111','2026-02-19 13:57:46.712115'),(87,3,10.12,0,8,'Temperature 10.12C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:51.726083','2026-02-19 13:57:51.726084'),(88,3,9.09,0,8,'Temperature 9.09C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:57:56.750903','2026-02-19 13:57:56.750905'),(89,3,11.23,0,8,'Temperature 11.23C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:58:06.790415','2026-02-19 13:58:06.790417'),(90,3,10.3,0,8,'Temperature 10.3C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:58:11.814969','2026-02-19 13:58:11.814970'),(91,3,9.4,0,8,'Temperature 9.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:58:31.896106','2026-02-19 13:58:31.896108'),(92,3,8.3,0,8,'Temperature 8.3C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:58:41.940394','2026-02-19 13:58:41.940398'),(93,3,10.95,0,8,'Temperature 10.95C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:58:56.993406','2026-02-19 13:58:56.993407'),(94,3,11.55,0,8,'Temperature 11.55C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:07.022444','2026-02-19 13:59:07.022446'),(95,3,10.54,0,8,'Temperature 10.54C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:12.055625','2026-02-19 13:59:12.055627'),(96,3,10.51,0,8,'Temperature 10.51C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:17.073427','2026-02-19 13:59:17.073429'),(97,3,8.95,0,8,'Temperature 8.95C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:22.094007','2026-02-19 13:59:22.094009'),(98,3,8.62,0,8,'Temperature 8.62C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:27.117460','2026-02-19 13:59:27.117462'),(99,3,10.1,0,8,'Temperature 10.1C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:32.130181','2026-02-19 13:59:32.130184'),(100,3,9.77,0,8,'Temperature 9.77C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:37.157104','2026-02-19 13:59:37.157106'),(101,3,10.5,0,8,'Temperature 10.5C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:42.174224','2026-02-19 13:59:42.174226'),(102,3,11.8,0,8,'Temperature 11.8C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:47.190508','2026-02-19 13:59:47.190510'),(103,3,10.51,0,8,'Temperature 10.51C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:52.212472','2026-02-19 13:59:52.212474'),(104,3,8.61,0,8,'Temperature 8.61C out of range (0.0C - 8.0C)',NULL,'2026-02-19 13:59:57.239379','2026-02-19 13:59:57.239381'),(105,3,8.91,0,8,'Temperature 8.91C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:02.267794','2026-02-19 14:00:02.267795'),(106,3,9.64,0,8,'Temperature 9.64C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:07.292517','2026-02-19 14:00:07.292519'),(107,3,11.05,0,8,'Temperature 11.05C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:12.307549','2026-02-19 14:00:12.307552'),(108,3,10.9,0,8,'Temperature 10.9C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:17.327323','2026-02-19 14:00:17.327326'),(109,3,11.66,0,8,'Temperature 11.66C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:22.340325','2026-02-19 14:00:22.340327'),(110,3,10.93,0,8,'Temperature 10.93C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:32.393807','2026-02-19 14:00:32.393812'),(111,3,11,0,8,'Temperature 11.0C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:37.420443','2026-02-19 14:00:37.420444'),(112,3,9.92,0,8,'Temperature 9.92C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:00:42.448090','2026-02-19 14:00:42.448092'),(113,3,10.33,0,8,'Temperature 10.33C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:01:12.591016','2026-02-19 14:01:12.591018'),(114,3,9.04,0,8,'Temperature 9.04C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:01:17.618905','2026-02-19 14:01:17.618907'),(115,3,8.5,0,8,'Temperature 8.5C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:01:22.631636','2026-02-19 14:01:22.631638'),(116,3,9.59,0,8,'Temperature 9.59C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:01:27.666175','2026-02-19 14:01:27.666177'),(117,3,9.39,0,8,'Temperature 9.39C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:01:32.684475','2026-02-19 14:01:32.684477'),(118,3,8.05,0,8,'Temperature 8.05C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:07.845557','2026-02-19 14:02:07.845560'),(119,3,8.98,0,8,'Temperature 8.98C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:22.935071','2026-02-19 14:02:22.935073'),(120,3,8.68,0,8,'Temperature 8.68C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:27.967912','2026-02-19 14:02:27.967913'),(121,3,10.25,0,8,'Temperature 10.25C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:32.993326','2026-02-19 14:02:32.993327'),(122,3,10.07,0,8,'Temperature 10.07C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:38.019320','2026-02-19 14:02:38.019324'),(123,3,8.4,0,8,'Temperature 8.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:02:53.095590','2026-02-19 14:02:53.095592'),(124,3,11.9,0,8,'Temperature 11.9C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:03:08.168189','2026-02-19 14:03:08.168191'),(125,3,9.45,0,8,'Temperature 9.45C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:03:13.180826','2026-02-19 14:03:13.180827'),(126,3,11.88,0,8,'Temperature 11.88C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:03:28.243212','2026-02-19 14:03:28.243214'),(127,3,8.76,0,8,'Temperature 8.76C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:03:33.267856','2026-02-19 14:03:33.267861'),(128,3,11.95,0,8,'Temperature 11.95C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:03:53.384859','2026-02-19 14:03:53.384862'),(129,3,8.4,0,8,'Temperature 8.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:08.457120','2026-02-19 14:04:08.457125'),(130,3,10.62,0,8,'Temperature 10.62C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:13.474482','2026-02-19 14:04:13.474484'),(131,3,8.69,0,8,'Temperature 8.69C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:23.507210','2026-02-19 14:04:23.507212'),(132,3,9.65,0,8,'Temperature 9.65C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:33.565031','2026-02-19 14:04:33.565039'),(133,3,10.56,0,8,'Temperature 10.56C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:38.601960','2026-02-19 14:04:38.601962'),(134,3,10.17,0,8,'Temperature 10.17C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:43.623423','2026-02-19 14:04:43.623426'),(135,3,8.25,0,8,'Temperature 8.25C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:48.645740','2026-02-19 14:04:48.645741'),(136,3,9.07,0,8,'Temperature 9.07C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:04:58.699504','2026-02-19 14:04:58.699505'),(137,3,11.13,0,8,'Temperature 11.13C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:13.756500','2026-02-19 14:05:13.756503'),(138,3,11.91,0,8,'Temperature 11.91C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:18.784269','2026-02-19 14:05:18.784271'),(139,3,9.38,0,8,'Temperature 9.38C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:23.811318','2026-02-19 14:05:23.811320'),(140,3,9.85,0,8,'Temperature 9.85C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:28.834386','2026-02-19 14:05:28.834389'),(141,3,11.03,0,8,'Temperature 11.03C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:38.879453','2026-02-19 14:05:38.879457'),(142,3,8.43,0,8,'Temperature 8.43C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:43.904353','2026-02-19 14:05:43.904355'),(143,3,9.4,0,8,'Temperature 9.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:48.918496','2026-02-19 14:05:48.918499'),(144,3,9.16,0,8,'Temperature 9.16C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:53.944523','2026-02-19 14:05:53.944529'),(145,3,9.55,0,8,'Temperature 9.55C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:05:58.971117','2026-02-19 14:05:58.971120'),(146,3,9.51,0,8,'Temperature 9.51C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:09.022527','2026-02-19 14:06:09.022529'),(147,3,9.75,0,8,'Temperature 9.75C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:14.039917','2026-02-19 14:06:14.039918'),(148,3,9.39,0,8,'Temperature 9.39C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:19.059519','2026-02-19 14:06:19.059522'),(149,3,10.1,0,8,'Temperature 10.1C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:24.108193','2026-02-19 14:06:24.108199'),(150,3,10.9,0,8,'Temperature 10.9C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:39.195357','2026-02-19 14:06:39.195364'),(151,3,8.12,0,8,'Temperature 8.12C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:49.255568','2026-02-19 14:06:49.255570'),(152,3,10.4,0,8,'Temperature 10.4C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:54.283641','2026-02-19 14:06:54.283643'),(153,3,9.18,0,8,'Temperature 9.18C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:06:59.309093','2026-02-19 14:06:59.309096'),(154,3,8.8,0,8,'Temperature 8.8C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:09.370906','2026-02-19 14:07:09.370907'),(155,3,10.06,0,8,'Temperature 10.06C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:14.409730','2026-02-19 14:07:14.409737'),(156,3,11.91,0,8,'Temperature 11.91C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:19.450196','2026-02-19 14:07:19.450202'),(157,3,11.32,0,8,'Temperature 11.32C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:29.492291','2026-02-19 14:07:29.492293'),(158,3,9.65,0,8,'Temperature 9.65C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:39.566624','2026-02-19 14:07:39.566626'),(159,3,11.12,0,8,'Temperature 11.12C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:44.602326','2026-02-19 14:07:44.602330'),(160,3,11.11,0,8,'Temperature 11.11C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:49.622615','2026-02-19 14:07:49.622617'),(161,3,9.46,0,8,'Temperature 9.46C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:07:54.646840','2026-02-19 14:07:54.646843'),(162,3,11.3,0,8,'Temperature 11.3C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:08:04.702198','2026-02-19 14:08:04.702199'),(163,3,10.55,0,8,'Temperature 10.55C out of range (0.0C - 8.0C)',NULL,'2026-02-19 14:08:09.732013','2026-02-19 14:08:09.732015');
UNLOCK TABLES;
DROP TABLE IF EXISTS `coupon_templates`;
CREATE TABLE `coupon_templates` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `coupon_type` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `value` double NOT NULL,
  `min_spend` double NOT NULL DEFAULT '0',
  `max_discount` double DEFAULT NULL,
  `total_limit` int DEFAULT NULL,
  `per_user_limit` int DEFAULT NULL,
  `issued_count` int NOT NULL DEFAULT '0',
  `used_count` int NOT NULL DEFAULT '0',
  `start_at` datetime(6) DEFAULT NULL,
  `end_at` datetime(6) DEFAULT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'active',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_coupon_templates_code` (`code`),
  KEY `ix_coupon_templates_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `coupon_templates` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `coupon_issues`;
CREATE TABLE `coupon_issues` (
  `id` int NOT NULL AUTO_INCREMENT,
  `template_id` int NOT NULL,
  `user_id` int NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'unused',
  `issued_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `used_at` datetime(6) DEFAULT NULL,
  `expires_at` datetime(6) DEFAULT NULL,
  `order_id` int DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_coupon_issues_template_id` (`template_id`),
  KEY `ix_coupon_issues_user_id` (`user_id`),
  KEY `ix_coupon_issues_status` (`status`),
  CONSTRAINT `fk_coupon_issues_template_id` FOREIGN KEY (`template_id`) REFERENCES `coupon_templates` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_coupon_issues_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `coupon_issues` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `delivery_point_inventory`;
CREATE TABLE `delivery_point_inventory` (
  `id` int NOT NULL AUTO_INCREMENT,
  `delivery_point_id` int NOT NULL,
  `product_id` int NOT NULL,
  `on_hand` int NOT NULL DEFAULT '0',
  `reserved` int NOT NULL DEFAULT '0',
  `version` int NOT NULL DEFAULT '0',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_delivery_point_inventory_point_product` (`delivery_point_id`,`product_id`),
  KEY `ix_delivery_point_inventory_delivery_point_id` (`delivery_point_id`),
  KEY `ix_delivery_point_inventory_product_id` (`product_id`),
  CONSTRAINT `fk_delivery_point_inventory_delivery_point_id` FOREIGN KEY (`delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_delivery_point_inventory_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=64 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `delivery_point_inventory` WRITE;
INSERT INTO `delivery_point_inventory` VALUES (1,3,18,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(2,2,18,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(3,1,18,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(4,3,19,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(5,2,19,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(6,1,19,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(7,3,22,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(8,2,22,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(9,1,22,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(10,3,23,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(11,2,23,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(12,1,23,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(13,3,9,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(14,2,9,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(15,1,9,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(16,3,10,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(17,2,10,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(18,1,10,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(19,3,11,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(20,2,11,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(21,1,11,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(22,3,12,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(23,2,12,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(24,1,12,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(25,3,1,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(26,2,1,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(27,1,1,101,0,0,'2026-02-19 12:28:54.325585','2026-02-19 13:54:13.509907'),(28,3,2,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(29,2,2,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(30,1,2,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(31,3,3,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(32,2,3,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(33,1,3,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(34,3,4,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(35,2,4,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(36,1,4,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(37,3,13,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(38,2,13,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(39,1,13,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(40,3,14,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(41,2,14,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(42,1,14,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(43,3,15,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(44,2,15,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(45,1,15,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(46,3,5,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(47,2,5,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(48,1,5,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(49,3,6,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(50,2,6,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(51,1,6,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(52,3,7,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(53,2,7,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(54,1,7,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(55,3,8,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(56,2,8,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(57,1,8,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(58,3,16,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(59,2,16,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(60,1,16,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(61,3,17,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(62,2,17,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585'),(63,1,17,100,0,0,'2026-02-19 12:28:54.325585','2026-02-19 12:28:54.325585');
UNLOCK TABLES;
DROP TABLE IF EXISTS `drone_telemetry`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `drone_telemetry` (
  `id` int NOT NULL AUTO_INCREMENT,
  `drone_id` int NOT NULL,
  `order_id` int DEFAULT NULL,
  `lat` double NOT NULL,
  `lng` double NOT NULL,
  `altitude_m` double NOT NULL,
  `speed_mps` double NOT NULL,
  `battery_pct` int NOT NULL,
  `temperature_c` double NOT NULL,
  `humidity_pct` int NOT NULL,
  `recorded_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_drone_telemetry_drone_id` (`drone_id`),
  KEY `ix_drone_telemetry_order_id` (`order_id`),
  KEY `ix_drone_telemetry_recorded_at` (`recorded_at`),
  CONSTRAINT `fk_drone_telemetry_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=256 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `drone_telemetry`
--
LOCK TABLES `drone_telemetry` WRITE;
/*!40000 ALTER TABLE `drone_telemetry` DISABLE KEYS */;
INSERT INTO `drone_telemetry` VALUES (1,4,3,36.726667156685174,117.1586719413763,120,12,91,9.65,52,'2026-02-19 13:46:53.456998'),(2,4,3,36.72622133865432,117.15829267119338,120,12,90,10.91,55,'2026-02-19 13:46:58.497913'),(3,4,3,36.726667151364126,117.15867193684953,120,12,89,11.98,73,'2026-02-19 13:47:03.528693'),(4,4,3,36.72622133333339,117.15829266666672,120,12,88,11.09,68,'2026-02-19 13:47:08.544452'),(5,4,3,36.72666715668512,117.15867194137624,120,12,87,10.45,74,'2026-02-19 13:47:13.564238'),(6,4,3,36.726221338654256,117.15829267119334,120,12,86,6.21,52,'2026-02-19 13:47:18.597838'),(7,4,3,36.72666715136418,117.15867193684957,120,12,85,6.17,55,'2026-02-19 13:47:23.615623'),(8,4,3,36.72622133333334,117.15829266666667,120,12,84,8.58,55,'2026-02-19 13:47:28.640043'),(9,4,3,36.72666715668517,117.1586719413763,120,12,83,6.03,58,'2026-02-19 13:47:33.652550'),(10,4,3,36.72622133865431,117.15829267119338,120,12,82,7.49,52,'2026-02-19 13:47:38.664354'),(11,4,3,36.726667151364126,117.15867193684953,120,12,81,11.58,56,'2026-02-19 13:47:43.689454'),(12,4,3,36.72622133333339,117.15829266666672,120,12,80,9.81,69,'2026-02-19 13:47:48.716550'),(13,4,3,36.72666715668512,117.15867194137624,120,12,79,11.45,69,'2026-02-19 13:47:53.730817'),(14,4,3,36.726221338654256,117.15829267119334,120,12,78,6.89,56,'2026-02-19 13:47:58.751675'),(15,4,3,36.72666715136418,117.15867193684957,120,12,77,8.68,49,'2026-02-19 13:48:03.775288'),(16,4,3,36.72622133333334,117.15829266666667,120,12,76,9.1,68,'2026-02-19 13:48:08.792258'),(17,4,3,36.72666715668517,117.1586719413763,120,12,75,7.72,65,'2026-02-19 13:48:13.823268'),(18,4,3,36.72622133865431,117.15829267119338,120,12,74,9.27,72,'2026-02-19 13:48:18.837479'),(19,4,3,36.726667151364126,117.15867193684953,120,12,73,7.44,51,'2026-02-19 13:48:23.863958'),(20,4,3,36.72622133333339,117.15829266666672,120,12,72,10.71,59,'2026-02-19 13:48:28.879516'),(21,4,3,36.72666715668512,117.15867194137624,120,12,71,11.49,67,'2026-02-19 13:48:33.894133'),(22,4,3,36.726221338654256,117.15829267119334,120,12,70,9.48,70,'2026-02-19 13:48:38.919531'),(23,4,3,36.72666715136418,117.15867193684957,120,12,69,7.75,55,'2026-02-19 13:48:43.935713'),(24,4,3,36.72622133333334,117.15829266666667,120,12,68,6.65,47,'2026-02-19 13:48:48.952885'),(25,4,3,36.72666715668517,117.1586719413763,120,12,67,7.41,64,'2026-02-19 13:48:53.979437'),(26,4,3,36.72622133865431,117.15829267119338,120,12,66,9.16,57,'2026-02-19 13:48:58.999785'),(27,4,3,36.726667151364126,117.15867193684953,120,12,65,7.97,62,'2026-02-19 13:49:04.013050'),(28,4,3,36.72622133333339,117.15829266666672,120,12,64,10.82,51,'2026-02-19 13:49:09.040210'),(29,4,3,36.72666715668512,117.15867194137624,120,12,63,10.89,54,'2026-02-19 13:49:14.068886'),(30,4,3,36.726221338654256,117.15829267119334,120,12,62,10.4,66,'2026-02-19 13:49:19.083798'),(31,4,3,36.72666715136418,117.15867193684957,120,12,61,11.5,58,'2026-02-19 13:49:24.114318'),(32,4,3,36.72622133333334,117.15829266666667,120,12,60,8.26,46,'2026-02-19 13:49:29.133693'),(33,4,3,36.72666715668517,117.1586719413763,120,12,59,7.42,57,'2026-02-19 13:49:34.165758'),(34,4,3,36.72622133865431,117.15829267119338,120,12,58,8.63,72,'2026-02-19 13:49:39.191264'),(35,4,3,36.726667151364126,117.15867193684953,120,12,57,11.2,59,'2026-02-19 13:49:44.223720'),(36,4,3,36.72622133333339,117.15829266666672,120,12,56,7.74,48,'2026-02-19 13:49:49.240851'),(37,4,3,36.72666715668512,117.15867194137624,120,12,55,7.91,67,'2026-02-19 13:49:54.262429'),(38,4,3,36.726221338654256,117.15829267119334,120,12,54,8.21,52,'2026-02-19 13:49:59.289942'),(39,4,3,36.72666715136418,117.15867193684957,120,12,53,6.92,51,'2026-02-19 13:50:04.305584'),(40,4,3,36.72622133333334,117.15829266666667,120,12,52,10.77,61,'2026-02-19 13:50:09.331566'),(41,4,3,36.72666715668517,117.1586719413763,120,12,51,9.58,69,'2026-02-19 13:50:14.363219'),(42,4,3,36.72622133865431,117.15829267119338,120,12,50,6.58,54,'2026-02-19 13:50:19.380438'),(43,4,3,36.726667151364126,117.15867193684953,120,12,49,10.3,74,'2026-02-19 13:50:24.392789'),(44,4,3,36.72622133333339,117.15829266666672,120,12,48,6.01,71,'2026-02-19 13:50:29.418331'),(45,4,3,36.72666715668512,117.15867194137624,120,12,47,6.88,50,'2026-02-19 13:50:34.433987'),(46,4,3,36.726221338654256,117.15829267119334,120,12,46,9.34,73,'2026-02-19 13:50:39.461885'),(47,4,3,36.72666715136418,117.15867193684957,120,12,45,8.78,58,'2026-02-19 13:50:44.488634'),(48,4,3,36.72622133333334,117.15829266666667,120,12,44,10.28,57,'2026-02-19 13:50:49.504930'),(49,4,3,36.72666715668517,117.1586719413763,120,12,43,10.43,55,'2026-02-19 13:50:54.531106'),(50,4,3,36.72622133865431,117.15829267119338,120,12,42,10.64,47,'2026-02-19 13:50:59.562869'),(51,4,3,36.726667151364126,117.15867193684953,120,12,41,11.97,71,'2026-02-19 13:51:04.590287'),(52,4,3,36.72622133333339,117.15829266666672,120,12,40,6.5,49,'2026-02-19 13:51:09.611616'),(53,4,3,36.72666715668512,117.15867194137624,120,12,39,7.12,69,'2026-02-19 13:51:14.637962'),(54,4,3,36.726221338654256,117.15829267119334,120,12,38,7.36,54,'2026-02-19 13:51:19.654133'),(55,4,3,36.72666715136418,117.15867193684957,120,12,37,7.56,51,'2026-02-19 13:51:24.668156'),(56,4,3,36.72622133333334,117.15829266666667,120,12,36,7.09,64,'2026-02-19 13:51:29.702889'),(57,4,3,36.72666715668517,117.1586719413763,120,12,35,9.31,70,'2026-02-19 13:51:34.724938'),(58,4,3,36.72622133865431,117.15829267119338,120,12,34,7.64,46,'2026-02-19 13:51:39.747895'),(59,4,3,36.726667151364126,117.15867193684953,120,12,33,7.86,62,'2026-02-19 13:51:44.770526'),(60,4,3,36.72622133333339,117.15829266666672,120,12,32,6.39,69,'2026-02-19 13:51:49.783409'),(61,4,3,36.72666715668512,117.15867194137624,120,12,31,9.33,67,'2026-02-19 13:51:54.807416'),(62,4,3,36.726221338654256,117.15829267119334,120,12,30,9.64,54,'2026-02-19 13:51:59.831908'),(63,4,3,36.72666715136418,117.15867193684957,120,12,29,6.67,46,'2026-02-19 13:52:04.845662'),(64,4,3,36.72622133333334,117.15829266666667,120,12,28,11.42,62,'2026-02-19 13:52:09.872648'),(65,4,3,36.72666715668517,117.1586719413763,120,12,27,7.71,68,'2026-02-19 13:52:14.898845'),(66,4,3,36.72622133865431,117.15829267119338,120,12,26,11.39,69,'2026-02-19 13:52:19.912168'),(67,4,3,36.726667151364126,117.15867193684953,120,12,25,7.35,53,'2026-02-19 13:52:24.936026'),(68,4,3,36.72622133333339,117.15829266666672,120,12,24,11.36,55,'2026-02-19 13:52:29.961804'),(69,4,3,36.72666715668512,117.15867194137624,120,12,23,8.11,66,'2026-02-19 13:52:34.976084'),(70,4,3,36.726221338654256,117.15829267119334,120,12,22,11.4,67,'2026-02-19 13:52:40.004846'),(71,4,3,36.72666715136418,117.15867193684957,120,12,21,11.35,47,'2026-02-19 13:52:45.036172'),(72,4,3,36.72622133333334,117.15829266666667,120,12,20,11.25,59,'2026-02-19 13:52:50.058129'),(73,4,3,36.72666715668517,117.1586719413763,120,12,19,7.72,74,'2026-02-19 13:52:55.071631'),(74,4,3,36.72622133865431,117.15829267119338,120,12,18,10.34,71,'2026-02-19 13:53:00.103579'),(75,4,3,36.726667151364126,117.15867193684953,120,12,17,11.84,66,'2026-02-19 13:53:05.125035'),(76,4,3,36.72622133333339,117.15829266666672,120,12,16,8.15,47,'2026-02-19 13:53:10.157150'),(77,4,3,36.72666715668512,117.15867194137624,120,12,15,6.05,59,'2026-02-19 13:53:15.173573'),(78,4,3,36.726221338654256,117.15829267119334,120,12,14,6.21,65,'2026-02-19 13:53:20.200080'),(79,4,3,36.72666715136418,117.15867193684957,120,12,13,6.4,52,'2026-02-19 13:53:25.224790'),(80,4,3,36.72622133333334,117.15829266666667,120,12,12,8.96,59,'2026-02-19 13:53:30.238166'),(81,4,3,36.72666715668517,117.1586719413763,120,12,11,6.51,57,'2026-02-19 13:53:35.265877'),(82,4,3,36.72622133865431,117.15829267119338,120,12,10,11.55,55,'2026-02-19 13:53:40.292207'),(83,4,3,36.726667151364126,117.15867193684953,120,12,9,11.23,72,'2026-02-19 13:53:45.319462'),(84,4,3,36.72622133333339,117.15829266666672,120,12,8,10.77,63,'2026-02-19 13:53:50.336041'),(85,4,3,36.72666715668512,117.15867194137624,120,12,7,8.61,58,'2026-02-19 13:53:55.361347'),(86,4,3,36.726221338654256,117.15829267119334,120,12,6,10.18,45,'2026-02-19 13:54:00.392141'),(87,4,3,36.72666715136418,117.15867193684957,120,12,5,6.89,62,'2026-02-19 13:54:05.414828'),(88,4,3,36.72622133333334,117.15829266666667,120,12,4,11.08,59,'2026-02-19 13:54:10.439644'),(89,4,3,36.72666715668517,117.1586719413763,120,12,3,11.94,67,'2026-02-19 13:54:15.468132'),(90,4,3,36.72622133865431,117.15829267119338,120,12,2,8.4,54,'2026-02-19 13:54:20.482517'),(91,4,3,36.726667151364126,117.15867193684953,120,12,1,10.8,71,'2026-02-19 13:54:25.499860'),(92,4,3,36.72622133333339,117.15829266666672,120,12,0,10.74,60,'2026-02-19 13:54:30.525921'),(93,4,3,36.72666715668512,117.15867194137624,120,12,99,6.6,53,'2026-02-19 13:54:35.552040'),(94,4,3,36.726221338654256,117.15829267119334,120,12,98,9.47,65,'2026-02-19 13:54:40.583344'),(95,4,3,36.72666715136418,117.15867193684957,120,12,97,6.12,72,'2026-02-19 13:54:45.610221'),(96,4,3,36.72622133333334,117.15829266666667,120,12,96,9.41,70,'2026-02-19 13:54:50.628170'),(97,4,3,36.72666715668517,117.1586719413763,120,12,95,9.19,48,'2026-02-19 13:54:55.664745'),(98,4,3,36.72622133865431,117.15829267119338,120,12,94,8.35,51,'2026-02-19 13:55:00.689254'),(99,4,3,36.726667151364126,117.15867193684953,120,12,93,10.5,68,'2026-02-19 13:55:05.707417'),(100,4,3,36.72622133333339,117.15829266666672,120,12,92,7.79,55,'2026-02-19 13:55:10.743750'),(101,4,3,36.72666715668512,117.15867194137624,120,12,91,6.75,64,'2026-02-19 13:55:15.773490'),(102,4,3,36.726221338654256,117.15829267119334,120,12,90,7.43,45,'2026-02-19 13:55:20.803731'),(103,4,3,36.72666715136418,117.15867193684957,120,12,89,11.86,55,'2026-02-19 13:55:25.844313'),(104,4,3,36.72622133333334,117.15829266666667,120,12,88,11.39,71,'2026-02-19 13:55:31.057348'),(105,4,3,36.72666715668517,117.1586719413763,120,12,87,8.54,67,'2026-02-19 13:55:36.093757'),(106,4,3,36.72622133865431,117.15829267119338,120,12,86,11.16,47,'2026-02-19 13:55:41.112331'),(107,4,3,36.726667151364126,117.15867193684953,120,12,85,9.03,68,'2026-02-19 13:55:46.142659'),(108,4,3,36.72622133333339,117.15829266666672,120,12,84,6.8,61,'2026-02-19 13:55:51.155815'),(109,4,3,36.72666715668512,117.15867194137624,120,12,83,8.46,58,'2026-02-19 13:55:56.172480'),(110,4,3,36.726221338654256,117.15829267119334,120,12,82,7.18,49,'2026-02-19 13:56:01.201066'),(111,4,3,36.72666715136418,117.15867193684957,120,12,81,11.26,73,'2026-02-19 13:56:06.228649'),(112,4,3,36.72622133333334,117.15829266666667,120,12,80,9.95,58,'2026-02-19 13:56:11.258101'),(113,4,3,36.72666715668517,117.1586719413763,120,12,79,11.67,51,'2026-02-19 13:56:16.285953'),(114,4,3,36.72622133865431,117.15829267119338,120,12,78,8.2,47,'2026-02-19 13:56:21.313282'),(115,4,3,36.726667151364126,117.15867193684953,120,12,77,9.31,54,'2026-02-19 13:56:26.341813'),(116,4,3,36.72622133333339,117.15829266666672,120,12,76,7.86,70,'2026-02-19 13:56:31.366930'),(117,4,3,36.72666715668512,117.15867194137624,120,12,75,9.9,66,'2026-02-19 13:56:36.394413'),(118,4,3,36.726221338654256,117.15829267119334,120,12,74,10.35,50,'2026-02-19 13:56:41.412718'),(119,4,3,36.72666715136418,117.15867193684957,120,12,73,9,71,'2026-02-19 13:56:46.429873'),(120,4,3,36.72622133333334,117.15829266666667,120,12,72,7.32,60,'2026-02-19 13:56:51.460153'),(121,4,3,36.72666715668517,117.1586719413763,120,12,71,8.62,64,'2026-02-19 13:56:56.490915'),(122,4,3,36.72622133865431,117.15829267119338,120,12,70,10.69,46,'2026-02-19 13:57:01.504930'),(123,4,3,36.726667151364126,117.15867193684953,120,12,69,11.41,69,'2026-02-19 13:57:06.530186'),(124,4,3,36.72622133333339,117.15829266666672,120,12,68,10.37,71,'2026-02-19 13:57:11.548002'),(125,4,3,36.72666715668512,117.15867194137624,120,12,67,11.83,54,'2026-02-19 13:57:16.566812'),(126,4,3,36.726221338654256,117.15829267119334,120,12,66,11.32,74,'2026-02-19 13:57:21.579179'),(127,4,3,36.72666715136418,117.15867193684957,120,12,65,9.47,59,'2026-02-19 13:57:26.596193'),(128,4,3,36.72622133333334,117.15829266666667,120,12,64,6.81,56,'2026-02-19 13:57:31.636555'),(129,4,3,36.72666715668517,117.1586719413763,120,12,63,8.03,71,'2026-02-19 13:57:36.666148'),(130,4,3,36.72622133865431,117.15829267119338,120,12,62,11.66,70,'2026-02-19 13:57:41.679382'),(131,4,3,36.726667151364126,117.15867193684953,120,12,61,11.86,71,'2026-02-19 13:57:46.706886'),(132,4,3,36.72622133333339,117.15829266666672,120,12,60,10.12,46,'2026-02-19 13:57:51.723871'),(133,4,3,36.72666715668512,117.15867194137624,120,12,59,9.09,61,'2026-02-19 13:57:56.748201'),(134,4,3,36.726221338654256,117.15829267119334,120,12,58,6.88,73,'2026-02-19 13:58:01.774247'),(135,4,3,36.72666715136418,117.15867193684957,120,12,57,11.23,57,'2026-02-19 13:58:06.788195'),(136,4,3,36.72622133333334,117.15829266666667,120,12,56,10.3,72,'2026-02-19 13:58:11.813072'),(137,4,3,36.72666715668517,117.1586719413763,120,12,55,6.8,55,'2026-02-19 13:58:16.837468'),(138,4,3,36.72622133865431,117.15829267119338,120,12,54,6.44,67,'2026-02-19 13:58:21.846276'),(139,4,3,36.726667151364126,117.15867193684953,120,12,53,7.32,67,'2026-02-19 13:58:26.861410'),(140,4,3,36.72622133333339,117.15829266666672,120,12,52,9.4,61,'2026-02-19 13:58:31.894125'),(141,4,3,36.72666715668512,117.15867194137624,120,12,51,6.08,61,'2026-02-19 13:58:36.906254'),(142,4,3,36.726221338654256,117.15829267119334,120,12,50,8.3,62,'2026-02-19 13:58:41.936283'),(143,4,3,36.72666715136418,117.15867193684957,120,12,49,6.65,52,'2026-02-19 13:58:46.952371'),(144,4,3,36.72622133333334,117.15829266666667,120,12,48,6.32,50,'2026-02-19 13:58:51.966814'),(145,4,3,36.72666715668517,117.1586719413763,120,12,47,10.95,46,'2026-02-19 13:58:56.991400'),(146,4,3,36.72622133865431,117.15829267119338,120,12,46,7.79,72,'2026-02-19 13:59:02.004376'),(147,4,3,36.726667151364126,117.15867193684953,120,12,45,11.55,71,'2026-02-19 13:59:07.020185'),(148,4,3,36.72622133333339,117.15829266666672,120,12,44,10.54,53,'2026-02-19 13:59:12.053237'),(149,4,3,36.72666715668512,117.15867194137624,120,12,43,10.51,71,'2026-02-19 13:59:17.071289'),(150,4,3,36.726221338654256,117.15829267119334,120,12,42,8.95,47,'2026-02-19 13:59:22.091928'),(151,4,3,36.72666715136418,117.15867193684957,120,12,41,8.62,46,'2026-02-19 13:59:27.115720'),(152,4,3,36.72622133333334,117.15829266666667,120,12,40,10.1,54,'2026-02-19 13:59:32.127490'),(153,4,3,36.72666715668517,117.1586719413763,120,12,39,9.77,63,'2026-02-19 13:59:37.154290'),(154,4,3,36.72622133865431,117.15829267119338,120,12,38,10.5,64,'2026-02-19 13:59:42.172120'),(155,4,3,36.726667151364126,117.15867193684953,120,12,37,11.8,56,'2026-02-19 13:59:47.186828'),(156,4,3,36.72622133333339,117.15829266666672,120,12,36,10.51,65,'2026-02-19 13:59:52.209719'),(157,4,3,36.72666715668512,117.15867194137624,120,12,35,8.61,51,'2026-02-19 13:59:57.236874'),(158,4,3,36.726221338654256,117.15829267119334,120,12,34,8.91,74,'2026-02-19 14:00:02.265931'),(159,4,3,36.72666715136418,117.15867193684957,120,12,33,9.64,45,'2026-02-19 14:00:07.290613'),(160,4,3,36.72622133333334,117.15829266666667,120,12,32,11.05,65,'2026-02-19 14:00:12.304836'),(161,4,3,36.72666715668517,117.1586719413763,120,12,31,10.9,62,'2026-02-19 14:00:17.324369'),(162,4,3,36.72622133865431,117.15829267119338,120,12,30,11.66,74,'2026-02-19 14:00:22.337266'),(163,4,3,36.726667151364126,117.15867193684953,120,12,29,7.69,62,'2026-02-19 14:00:27.374795'),(164,4,3,36.72622133333339,117.15829266666672,120,12,28,10.93,66,'2026-02-19 14:00:32.391075'),(165,4,3,36.72666715668512,117.15867194137624,120,12,27,11,71,'2026-02-19 14:00:37.418224'),(166,4,3,36.726221338654256,117.15829267119334,120,12,26,9.92,66,'2026-02-19 14:00:42.444777'),(167,4,3,36.72666715136418,117.15867193684957,120,12,25,7.64,51,'2026-02-19 14:00:47.472858'),(168,4,3,36.72622133333334,117.15829266666667,120,12,24,6.73,48,'2026-02-19 14:00:52.499290'),(169,4,3,36.72666715668517,117.1586719413763,120,12,23,7.91,61,'2026-02-19 14:00:57.515163'),(170,4,3,36.72622133865431,117.15829267119338,120,12,22,7.79,53,'2026-02-19 14:01:02.529692'),(171,4,3,36.726667151364126,117.15867193684953,120,12,21,6.22,71,'2026-02-19 14:01:07.558895'),(172,4,3,36.72622133333339,117.15829266666672,120,12,20,10.33,60,'2026-02-19 14:01:12.587811'),(173,4,3,36.72666715668512,117.15867194137624,120,12,19,9.04,59,'2026-02-19 14:01:17.616737'),(174,4,3,36.726221338654256,117.15829267119334,120,12,18,8.5,71,'2026-02-19 14:01:22.628912'),(175,4,3,36.72666715136418,117.15867193684957,120,12,17,9.59,67,'2026-02-19 14:01:27.652983'),(176,4,3,36.72622133333334,117.15829266666667,120,12,16,9.39,61,'2026-02-19 14:01:32.681473'),(177,4,3,36.72666715668517,117.1586719413763,120,12,15,7.82,56,'2026-02-19 14:01:37.714339'),(178,4,3,36.72622133865431,117.15829267119338,120,12,14,7.95,72,'2026-02-19 14:01:42.729341'),(179,4,3,36.726667151364126,117.15867193684953,120,12,13,6.6,56,'2026-02-19 14:01:47.750473'),(180,4,3,36.72622133333339,117.15829266666672,120,12,12,6.01,55,'2026-02-19 14:01:52.783708'),(181,4,3,36.72666715668512,117.15867194137624,120,12,11,7.68,67,'2026-02-19 14:01:57.798142'),(182,4,3,36.726221338654256,117.15829267119334,120,12,10,7.26,56,'2026-02-19 14:02:02.811084'),(183,4,3,36.72666715136418,117.15867193684957,120,12,9,8.05,64,'2026-02-19 14:02:07.840801'),(184,4,3,36.72622133333334,117.15829266666667,120,12,8,7.39,74,'2026-02-19 14:02:12.874381'),(185,4,3,36.72666715668517,117.1586719413763,120,12,7,6.88,59,'2026-02-19 14:02:17.900449'),(186,4,3,36.72622133865431,117.15829267119338,120,12,6,8.98,45,'2026-02-19 14:02:22.930153'),(187,4,3,36.726667151364126,117.15867193684953,120,12,5,8.68,47,'2026-02-19 14:02:27.964130'),(188,4,3,36.72622133333339,117.15829266666672,120,12,4,10.25,45,'2026-02-19 14:02:32.991317'),(189,4,3,36.72666715668512,117.15867194137624,120,12,3,10.07,60,'2026-02-19 14:02:38.016013'),(190,4,3,36.726221338654256,117.15829267119334,120,12,2,6.3,56,'2026-02-19 14:02:43.042651'),(191,4,3,36.72666715136418,117.15867193684957,120,12,1,7.78,55,'2026-02-19 14:02:48.066943'),(192,4,3,36.72622133333334,117.15829266666667,120,12,0,8.4,59,'2026-02-19 14:02:53.093196'),(193,4,3,36.72666715668517,117.1586719413763,120,12,99,6.62,63,'2026-02-19 14:02:58.119510'),(194,4,3,36.72622133865431,117.15829267119338,120,12,98,6.82,51,'2026-02-19 14:03:03.147318'),(195,4,3,36.726667151364126,117.15867193684953,120,12,97,11.9,66,'2026-02-19 14:03:08.164759'),(196,4,3,36.72622133333339,117.15829266666672,120,12,96,9.45,46,'2026-02-19 14:03:13.178896'),(197,4,3,36.72666715668512,117.15867194137624,120,12,95,8,50,'2026-02-19 14:03:18.202622'),(198,4,3,36.726221338654256,117.15829267119334,120,12,94,6.4,56,'2026-02-19 14:03:23.225946'),(199,4,3,36.72666715136418,117.15867193684957,120,12,93,11.88,72,'2026-02-19 14:03:28.241350'),(200,4,3,36.72622133333334,117.15829266666667,120,12,92,8.76,73,'2026-02-19 14:03:33.260691'),(201,4,3,36.72666715668517,117.1586719413763,120,12,91,7.01,49,'2026-02-19 14:03:38.285732'),(202,4,3,36.72622133865431,117.15829267119338,120,12,90,6.14,55,'2026-02-19 14:03:43.316348'),(203,4,3,36.726667151364126,117.15867193684953,120,12,89,6.6,46,'2026-02-19 14:03:48.354453'),(204,4,3,36.72622133333339,117.15829266666672,120,12,88,11.95,58,'2026-02-19 14:03:53.382450'),(205,4,3,36.72666715668512,117.15867194137624,120,12,87,6.77,62,'2026-02-19 14:03:58.398154'),(206,4,3,36.726221338654256,117.15829267119334,120,12,86,7.06,69,'2026-02-19 14:04:03.426319'),(207,4,3,36.72666715136418,117.15867193684957,120,12,85,8.4,50,'2026-02-19 14:04:08.453408'),(208,4,3,36.72622133333334,117.15829266666667,120,12,84,10.62,59,'2026-02-19 14:04:13.471434'),(209,4,3,36.72666715668517,117.1586719413763,120,12,83,7.7,45,'2026-02-19 14:04:18.489295'),(210,4,3,36.72622133865431,117.15829267119338,120,12,82,8.69,57,'2026-02-19 14:04:23.504321'),(211,4,3,36.726667151364126,117.15867193684953,120,12,81,7.37,46,'2026-02-19 14:04:28.532515'),(212,4,3,36.72622133333339,117.15829266666672,120,12,80,9.65,68,'2026-02-19 14:04:33.557830'),(213,4,3,36.72666715668512,117.15867194137624,120,12,79,10.56,70,'2026-02-19 14:04:38.599777'),(214,4,3,36.726221338654256,117.15829267119334,120,12,78,10.17,64,'2026-02-19 14:04:43.620288'),(215,4,3,36.72666715136418,117.15867193684957,120,12,77,8.25,70,'2026-02-19 14:04:48.643787'),(216,4,3,36.72622133333334,117.15829266666667,120,12,76,7.21,52,'2026-02-19 14:04:53.683449'),(217,4,3,36.72666715668517,117.1586719413763,120,12,75,9.07,68,'2026-02-19 14:04:58.697095'),(218,4,3,36.72622133865431,117.15829267119338,120,12,74,6.62,54,'2026-02-19 14:05:03.710710'),(219,4,3,36.726667151364126,117.15867193684953,120,12,73,7.2,73,'2026-02-19 14:05:08.726583'),(220,4,3,36.72622133333339,117.15829266666672,120,12,72,11.13,59,'2026-02-19 14:05:13.752863'),(221,4,3,36.72666715668512,117.15867194137624,120,12,71,11.91,69,'2026-02-19 14:05:18.782032'),(222,4,3,36.726221338654256,117.15829267119334,120,12,70,9.38,58,'2026-02-19 14:05:23.808084'),(223,4,3,36.72666715136418,117.15867193684957,120,12,69,9.85,60,'2026-02-19 14:05:28.830170'),(224,4,3,36.72622133333334,117.15829266666667,120,12,68,6.47,72,'2026-02-19 14:05:33.848004'),(225,4,3,36.72666715668517,117.1586719413763,120,12,67,11.03,49,'2026-02-19 14:05:38.876102'),(226,4,3,36.72622133865431,117.15829267119338,120,12,66,8.43,46,'2026-02-19 14:05:43.902207'),(227,4,3,36.726667151364126,117.15867193684953,120,12,65,9.4,69,'2026-02-19 14:05:48.915475'),(228,4,3,36.72622133333339,117.15829266666672,120,12,64,9.16,61,'2026-02-19 14:05:53.939730'),(229,4,3,36.72666715668512,117.15867194137624,120,12,63,9.55,52,'2026-02-19 14:05:58.965688'),(230,4,3,36.726221338654256,117.15829267119334,120,12,62,6.21,60,'2026-02-19 14:06:03.990681'),(231,4,3,36.72666715136418,117.15867193684957,120,12,61,9.51,62,'2026-02-19 14:06:09.020773'),(232,4,3,36.72622133333334,117.15829266666667,120,12,60,9.75,61,'2026-02-19 14:06:14.037781'),(233,4,3,36.72666715668517,117.1586719413763,120,12,59,9.39,45,'2026-02-19 14:06:19.055644'),(234,4,3,36.72622133865431,117.15829267119338,120,12,58,10.1,59,'2026-02-19 14:06:24.099029'),(235,4,3,36.726667151364126,117.15867193684953,120,12,57,7.74,53,'2026-02-19 14:06:29.132232'),(236,4,3,36.72622133333339,117.15829266666672,120,12,56,7.43,64,'2026-02-19 14:06:34.163911'),(237,4,3,36.72666715668512,117.15867194137624,120,12,55,10.9,48,'2026-02-19 14:06:39.190260'),(238,4,3,36.726221338654256,117.15829267119334,120,12,54,6.08,62,'2026-02-19 14:06:44.225333'),(239,4,3,36.72666715136418,117.15867193684957,120,12,53,8.12,45,'2026-02-19 14:06:49.253037'),(240,4,3,36.72622133333334,117.15829266666667,120,12,52,10.4,56,'2026-02-19 14:06:54.279886'),(241,4,3,36.72666715668517,117.1586719413763,120,12,51,9.18,63,'2026-02-19 14:06:59.306793'),(242,4,3,36.72622133865431,117.15829267119338,120,12,50,6.74,72,'2026-02-19 14:07:04.334400'),(243,4,3,36.726667151364126,117.15867193684953,120,12,49,8.8,74,'2026-02-19 14:07:09.367927'),(244,4,3,36.72622133333339,117.15829266666672,120,12,48,10.06,67,'2026-02-19 14:07:14.402563'),(245,4,3,36.72666715668512,117.15867194137624,120,12,47,11.91,66,'2026-02-19 14:07:19.442032'),(246,4,3,36.726221338654256,117.15829267119334,120,12,46,6.77,64,'2026-02-19 14:07:24.464413'),(247,4,3,36.72666715136418,117.15867193684957,120,12,45,11.32,60,'2026-02-19 14:07:29.490346'),(248,4,3,36.72622133333334,117.15829266666667,120,12,44,6.9,59,'2026-02-19 14:07:34.529560'),(249,4,3,36.72666715668517,117.1586719413763,120,12,43,9.65,57,'2026-02-19 14:07:39.564177'),(250,4,3,36.72622133865431,117.15829267119338,120,12,42,11.12,64,'2026-02-19 14:07:44.596399'),(251,4,3,36.726667151364126,117.15867193684953,120,12,41,11.11,59,'2026-02-19 14:07:49.620246'),(252,4,3,36.72622133333339,117.15829266666672,120,12,40,9.46,62,'2026-02-19 14:07:54.644292'),(253,4,3,36.72666715668512,117.15867194137624,120,12,39,6.83,60,'2026-02-19 14:07:59.665894'),(254,4,3,36.726221338654256,117.15829267119334,120,12,38,11.3,50,'2026-02-19 14:08:04.699884'),(255,4,3,36.72666715136418,117.15867193684957,120,12,37,10.55,73,'2026-02-19 14:08:09.729283');
/*!40000 ALTER TABLE `drone_telemetry` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `drones`
--
DROP TABLE IF EXISTS `feedback`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `feedback` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `user_id` int NOT NULL,
  `rating` int NOT NULL,
  `comment` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `photos_json` text COLLATE utf8mb4_unicode_ci,
  `is_public` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_feedback_order_id` (`order_id`),
  KEY `ix_feedback_order_id` (`order_id`),
  KEY `ix_feedback_user_id` (`user_id`),
  CONSTRAINT `fk_feedback_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_feedback_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `feedback`
--
LOCK TABLES `feedback` WRITE;
/*!40000 ALTER TABLE `feedback` DISABLE KEYS */;
/*!40000 ALTER TABLE `feedback` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `finance_entries`
--
DROP TABLE IF EXISTS `finance_entries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `finance_entries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `entry_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `source_type` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `source_id` int DEFAULT NULL,
  `amount` decimal(12,2) NOT NULL DEFAULT '0.00',
  `occurred_at` datetime(6) NOT NULL,
  `notes` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_by` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_finance_entries_type` (`entry_type`),
  KEY `ix_finance_entries_occurred_at` (`occurred_at`),
  KEY `fk_finance_entries_created_by` (`created_by`),
  CONSTRAINT `fk_finance_entries_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `finance_entries`
--
LOCK TABLES `finance_entries` WRITE;
/*!40000 ALTER TABLE `finance_entries` DISABLE KEYS */;
/*!40000 ALTER TABLE `finance_entries` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `finance_reconciliations`
--
DROP TABLE IF EXISTS `finance_reconciliations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `finance_reconciliations` (
  `id` int NOT NULL AUTO_INCREMENT,
  `period_start` date NOT NULL,
  `period_end` date NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'open',
  `income_total` decimal(12,2) NOT NULL DEFAULT '0.00',
  `cost_total` decimal(12,2) NOT NULL DEFAULT '0.00',
  `adjustment_total` decimal(12,2) NOT NULL DEFAULT '0.00',
  `profit_total` decimal(12,2) NOT NULL DEFAULT '0.00',
  `discrepancy_total` decimal(12,2) NOT NULL DEFAULT '0.00',
  `notes` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_by` int DEFAULT NULL,
  `closed_by` int DEFAULT NULL,
  `closed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_finance_reconciliations_period` (`period_start`,`period_end`),
  KEY `ix_finance_reconciliations_status` (`status`),
  KEY `fk_finance_reconciliations_created_by` (`created_by`),
  KEY `fk_finance_reconciliations_closed_by` (`closed_by`),
  CONSTRAINT `fk_finance_reconciliations_closed_by` FOREIGN KEY (`closed_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_finance_reconciliations_created_by` FOREIGN KEY (`created_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `finance_reconciliations`
--
LOCK TABLES `finance_reconciliations` WRITE;
/*!40000 ALTER TABLE `finance_reconciliations` DISABLE KEYS */;
/*!40000 ALTER TABLE `finance_reconciliations` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `inventory_flows`
--
DROP TABLE IF EXISTS `inventory_flows`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `inventory_flows` (
  `id` int NOT NULL AUTO_INCREMENT,
  `delivery_point_id` int NOT NULL,
  `product_id` int NOT NULL,
  `flow_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `quantity` int NOT NULL,
  `source_order_id` int DEFAULT NULL,
  `operator_id` int DEFAULT NULL,
  `remarks` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_inventory_flows_delivery_point_id` (`delivery_point_id`),
  KEY `ix_inventory_flows_product_id` (`product_id`),
  KEY `ix_inventory_flows_source_order_id` (`source_order_id`),
  KEY `ix_inventory_flows_created_at` (`created_at`),
  CONSTRAINT `fk_inventory_flows_delivery_point_id` FOREIGN KEY (`delivery_point_id`) REFERENCES `delivery_points` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_inventory_flows_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `inventory_flows`
--
LOCK TABLES `inventory_flows` WRITE;
/*!40000 ALTER TABLE `inventory_flows` DISABLE KEYS */;
INSERT INTO `inventory_flows` VALUES (1,1,1,'in',1,NULL,NULL,NULL,'2026-02-19 13:54:13.516133');
/*!40000 ALTER TABLE `inventory_flows` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `marketing_campaigns`
--
DROP TABLE IF EXISTS `marketing_campaigns`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `marketing_campaigns` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'draft',
  `start_at` datetime(6) DEFAULT NULL,
  `end_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_marketing_campaigns_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `marketing_campaigns`
--
LOCK TABLES `marketing_campaigns` WRITE;
/*!40000 ALTER TABLE `marketing_campaigns` DISABLE KEYS */;
/*!40000 ALTER TABLE `marketing_campaigns` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `membership_ledger`
--
DROP TABLE IF EXISTS `membership_ledger`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `membership_ledger` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `order_id` int NOT NULL,
  `points_change` int NOT NULL,
  `spend_amount` double NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_membership_ledger_order` (`order_id`),
  KEY `ix_membership_ledger_user_id` (`user_id`),
  CONSTRAINT `fk_membership_ledger_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_membership_ledger_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `membership_ledger`
--
LOCK TABLES `membership_ledger` WRITE;
/*!40000 ALTER TABLE `membership_ledger` DISABLE KEYS */;
/*!40000 ALTER TABLE `membership_ledger` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `membership_tiers`
--
DROP TABLE IF EXISTS `membership_tiers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `membership_tiers` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `level` int NOT NULL,
  `quarter_spend_threshold` double NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_membership_tiers_code` (`code`),
  KEY `ix_membership_tiers_level` (`level`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `membership_tiers`
--
LOCK TABLES `membership_tiers` WRITE;
/*!40000 ALTER TABLE `membership_tiers` DISABLE KEYS */;
INSERT INTO `membership_tiers` VALUES (1,'tier_1','闈掗摐浼氬憳',1,100,'2026-02-19 12:28:54.322173','2026-02-19 12:28:54.322173'),(2,'tier_2','鐧介摱浼氬憳',2,300,'2026-02-19 12:28:54.322173','2026-02-19 12:28:54.322173'),(3,'tier_3','榛勯噾浼氬憳',3,500,'2026-02-19 12:28:54.322173','2026-02-19 12:28:54.322173'),(4,'tier_4','閾傞噾浼氬憳',4,1000,'2026-02-19 12:28:54.322173','2026-02-19 12:28:54.322173'),(5,'tier_5','閽荤煶浼氬憳',5,5000,'2026-02-19 12:28:54.322173','2026-02-19 12:28:54.322173');
/*!40000 ALTER TABLE `membership_tiers` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `memberships`
--
DROP TABLE IF EXISTS `memberships`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `memberships` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `tier` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `points` int NOT NULL DEFAULT '0',
  `annual_spend` double NOT NULL DEFAULT '0',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_memberships_user_id` (`user_id`),
  KEY `ix_memberships_user_id` (`user_id`),
  CONSTRAINT `fk_memberships_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `memberships`
--
LOCK TABLES `memberships` WRITE;
/*!40000 ALTER TABLE `memberships` DISABLE KEYS */;
/*!40000 ALTER TABLE `memberships` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `order_items`
--
DROP TABLE IF EXISTS `order_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int DEFAULT NULL,
  `name` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `quantity` int NOT NULL,
  `unit_price` double NOT NULL,
  `total_price` double NOT NULL,
  `cold_chain_type` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_order_items_order_id` (`order_id`),
  KEY `ix_order_items_product_id` (`product_id`),
  CONSTRAINT `fk_order_items_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_order_items_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
--
-- Dumping data for table `order_items`
--
LOCK TABLES `order_items` WRITE;
/*!40000 ALTER TABLE `order_items` DISABLE KEYS */;
INSERT INTO `order_items` VALUES (1,1,1,'鏅哄埄杞﹀帢瀛?2kg',1,169,169,'cold','2026-02-19 12:28:54.328595','2026-02-19 12:28:54.328595'),(2,2,2,'鑽夎帗绀肩洅 1.5kg',1,99,99,'cold','2026-02-19 12:28:54.328595','2026-02-19 12:28:54.328595'),(3,4,1,'鏅哄埄杞﹀帢瀛?2kg',1,169,169,'cold','2026-02-19 16:46:11.276548','2026-02-19 16:46:11.276548');
/*!40000 ALTER TABLE `order_items` ENABLE KEYS */;
UNLOCK TABLES;
--
-- Table structure for table `orders`
--
DROP TABLE IF EXISTS `payments`;
CREATE TABLE `payments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `amount` double NOT NULL,
  `method` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL,
  `idempotency_key` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payments_order_id` (`order_id`),
  UNIQUE KEY `uq_payments_idempotency_key` (`idempotency_key`),
  KEY `ix_payments_order_id` (`order_id`),
  CONSTRAINT `fk_payments_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `payments` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `permissions`;
CREATE TABLE `permissions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(128) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_permissions_code` (`code`),
  KEY `ix_permissions_code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=40 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `permissions` WRITE;
INSERT INTO `permissions` VALUES (1,'dashboard:read','鏌ョ湅浠〃鐩?,'鏌ョ湅杩愯惀鏍稿績鎸囨爣'),(2,'system:rbac:read','鏌ョ湅瑙掕壊鏉冮檺','鏌ョ湅瑙掕壊/鏉冮檺/鍒嗛厤鍏崇郴'),(3,'system:rbac:write','绠＄悊瑙掕壊鏉冮檺','鍒涘缓/缂栬緫/鍒犻櫎瑙掕壊涓庢潈闄愬垎閰?),(4,'system:employee:manage','绠＄悊鍛樺伐','鍒涘缓/缂栬緫/绂佺敤鍛樺伐璐﹀彿'),(5,'system:consumer:manage','绠＄悊娑堣垂鑰?,'鏌ョ湅/绂佺敤/閲嶇疆娑堣垂鑰呰处鍙?),(6,'product:read','鏌ョ湅鍟嗗搧','鍟嗗搧鍒楄〃涓庤鎯?),(7,'product:create','鏂板鍟嗗搧','鍒涘缓鍟嗗搧'),(8,'product:update','缂栬緫鍟嗗搧','缂栬緫鍟嗗搧淇℃伅'),(9,'product:delete','鍒犻櫎鍟嗗搧','鍒犻櫎鍟嗗搧'),(10,'product:import','鎵归噺瀵煎叆鍟嗗搧','瀵煎叆鍟嗗搧鏁版嵁'),(11,'product-category:manage','鍒嗙被绠＄悊','缁存姢鍟嗗搧鍒嗙被'),(12,'inventory:read','鏌ョ湅搴撳瓨','鏌ョ湅搴撳瓨涓庡簱瀛樻祦姘?),(13,'inventory:adjust','璋冩暣搴撳瓨','鍏ュ簱/鍑哄簱/搴撳瓨璋冩暣'),(14,'order:read','鏌ョ湅璁㈠崟','璁㈠崟鍒楄〃涓庤鎯?),(15,'order:dispatch','娲惧崟閰嶉€?,'璁㈠崟娲惧崟/鍒嗛厤鏃犱汉鏈?),(16,'order:status','鏇存柊璁㈠崟鐘舵€?,'鏇存柊璁㈠崟鐘舵€?),(17,'order:address','淇敼璁㈠崟鍦板潃','璁㈠崟鍦板潃璋冩暣涓庢敼娲?),(18,'delivery-point:manage','閰嶉€佺偣绠＄悊','閰嶉€佺偣缁存姢'),(19,'drone:read','鏌ョ湅鏃犱汉鏈?,'鏌ョ湅鏃犱汉鏈轰笌鐩戞帶'),(20,'drone:create','鏂板鏃犱汉鏈?,'鏂板鏃犱汉鏈?),(21,'drone:update','缂栬緫鏃犱汉鏈?,'缂栬緫鏃犱汉鏈?),(22,'alert:read','鏌ョ湅鍛婅','鍐烽摼鍛婅涓庣郴缁熸彁閱?),(23,'marketing:campaign:manage','娲诲姩绠＄悊','娲诲姩鍒涘缓涓庣淮鎶?),(24,'marketing:coupon:manage','浼樻儬鍒哥鐞?,'浼樻儬鍒告ā鏉跨淮鎶?),(25,'marketing:coupon:issue','鍙戞斁浼樻儬鍒?,'浼樻儬鍒稿彂鏀句笌鏍搁攢'),(26,'membership:read','鏌ョ湅浼氬憳','鏌ョ湅浼氬憳绛夌骇涓庣Н鍒?),(27,'feedback:read','璇勪环绠＄悊','鏌ョ湅璇勪环涓庡弽棣?),(28,'procurement:rule:manage','閲囪喘瑙勫垯绠＄悊','闃堝€间笌璐熻矗浜鸿缃?),(29,'procurement:alert:read','閲囪喘鎻愰啋','閲囪喘鎻愰啋鏌ョ湅涓庡鐞?),(30,'procurement:request:create','閲囪喘鐢宠','鍒涘缓閲囪喘鐢宠'),(31,'procurement:request:approve','閲囪喘鐢宠瀹℃壒','瀹℃牳閲囪喘鐢宠'),(32,'procurement:order:manage','閲囪喘鍗曠鐞?,'閲囪喘鍗曞垱寤轰笌鏇存柊'),(33,'procurement:order:approve','閲囪喘鍗曞鎵?,'瀹℃壒閲囪喘鍗?),(34,'procurement:receipt:verify','鍏ュ簱鏍搁獙','鍏ュ簱鍗曟瘮瀵逛笌鏍搁獙'),(35,'finance:read','璐㈠姟鏌ョ湅','鏌ョ湅鏀跺叆/鎴愭湰/鎶ヨ〃'),(36,'finance:manage','璐㈠姟绠＄悊','鏀跺叆鎴愭湰/鍒╂鼎鎶ヨ〃/瀵硅处'),(37,'delivery:manage','閰嶉€佺鐞?,'鏃犱汉鏈洪厤閫佷换鍔′笌鍐烽摼鐩戞帶'),(38,'warehouse:manage','浠撳偍绠＄悊','搴撳瓨/鍏ュ簱/鍑哄簱/娴佹按'),(39,'market:manage','甯傚満绠＄悊','娲诲姩/浼樻儬鍒?浼氬憳/涓婃柊');
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_alerts`;
CREATE TABLE `procurement_alerts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `category_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `product_id` int NOT NULL,
  `current_stock` int NOT NULL,
  `threshold` int NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_procurement_alerts_status` (`status`),
  KEY `fk_procurement_alerts_product_id` (`product_id`),
  CONSTRAINT `fk_procurement_alerts_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_alerts` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_category_rules`;
CREATE TABLE `procurement_category_rules` (
  `id` int NOT NULL AUTO_INCREMENT,
  `category_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `threshold` int NOT NULL DEFAULT '0',
  `manager_id` int DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_procurement_category_rules_code` (`category_code`),
  KEY `fk_procurement_category_rules_manager_id` (`manager_id`),
  CONSTRAINT `fk_procurement_category_rules_manager_id` FOREIGN KEY (`manager_id`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_category_rules` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_category_staff`;
CREATE TABLE `procurement_category_staff` (
  `category_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `admin_id` int NOT NULL,
  PRIMARY KEY (`category_code`,`admin_id`),
  KEY `fk_procurement_category_staff_admin_id` (`admin_id`),
  CONSTRAINT `fk_procurement_category_staff_admin_id` FOREIGN KEY (`admin_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_category_staff` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_requests`;
CREATE TABLE `procurement_requests` (
  `id` int NOT NULL AUTO_INCREMENT,
  `request_no` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `category_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `requester_id` int NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `remark` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_procurement_requests_no` (`request_no`),
  KEY `ix_procurement_requests_status` (`status`),
  KEY `fk_procurement_requests_requester_id` (`requester_id`),
  CONSTRAINT `fk_procurement_requests_requester_id` FOREIGN KEY (`requester_id`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_requests` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_orders`;
CREATE TABLE `procurement_orders` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_no` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL,
  `request_id` int NOT NULL,
  `category_code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `approved_by` int DEFAULT NULL,
  `approved_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_procurement_orders_no` (`order_no`),
  KEY `ix_procurement_orders_status` (`status`),
  KEY `fk_procurement_orders_request_id` (`request_id`),
  KEY `fk_procurement_orders_approved_by` (`approved_by`),
  CONSTRAINT `fk_procurement_orders_approved_by` FOREIGN KEY (`approved_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL,
  CONSTRAINT `fk_procurement_orders_request_id` FOREIGN KEY (`request_id`) REFERENCES `procurement_requests` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_orders` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_order_items`;
CREATE TABLE `procurement_order_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_procurement_order_items_order_id` (`order_id`),
  CONSTRAINT `fk_procurement_order_items_order_id` FOREIGN KEY (`order_id`) REFERENCES `procurement_orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_order_items` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_receipts`;
CREATE TABLE `procurement_receipts` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `delivery_point_id` int DEFAULT NULL,
  `received_by` int NOT NULL,
  `status` varchar(16) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending',
  `verified_by` int DEFAULT NULL,
  `verified_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_procurement_receipts_status` (`status`),
  KEY `ix_procurement_receipts_delivery_point_id` (`delivery_point_id`),
  KEY `fk_procurement_receipts_order_id` (`order_id`),
  KEY `fk_procurement_receipts_received_by` (`received_by`),
  KEY `fk_procurement_receipts_verified_by` (`verified_by`),
  CONSTRAINT `fk_procurement_receipts_order_id` FOREIGN KEY (`order_id`) REFERENCES `procurement_orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_procurement_receipts_received_by` FOREIGN KEY (`received_by`) REFERENCES `admin_accounts` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_procurement_receipts_verified_by` FOREIGN KEY (`verified_by`) REFERENCES `admin_accounts` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_receipts` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_receipt_items`;
CREATE TABLE `procurement_receipt_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `receipt_id` int NOT NULL,
  `product_id` int NOT NULL,
  `expected_qty` int NOT NULL,
  `actual_qty` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_procurement_receipt_items_receipt_id` (`receipt_id`),
  CONSTRAINT `fk_procurement_receipt_items_receipt_id` FOREIGN KEY (`receipt_id`) REFERENCES `procurement_receipts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_receipt_items` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `procurement_request_items`;
CREATE TABLE `procurement_request_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `request_id` int NOT NULL,
  `product_id` int NOT NULL,
  `quantity` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ix_procurement_request_items_request_id` (`request_id`),
  CONSTRAINT `fk_procurement_request_items_request_id` FOREIGN KEY (`request_id`) REFERENCES `procurement_requests` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `procurement_request_items` WRITE;
UNLOCK TABLES;
DROP TABLE IF EXISTS `product_categories`;
CREATE TABLE `product_categories` (
  `id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `name` varchar(64) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT '1',
  `sort_order` int NOT NULL DEFAULT '0',
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_product_categories_code` (`code`),
  UNIQUE KEY `uq_product_categories_name` (`name`),
  KEY `ix_product_categories_active` (`is_active`),
  KEY `ix_product_categories_sort` (`sort_order`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `product_categories` WRITE;
INSERT INTO `product_categories` VALUES (1,'vegetable','钄彍','鏂伴矞鏈夋満钄彍',1,15,'2026-02-19 12:28:54.322754','2026-02-19 12:28:54.322754'),(2,'bakery','鐑樼剻','铔嬬硶/闈㈠寘/鐢滃搧',1,50,'2026-02-19 12:28:54.322754','2026-02-19 12:28:54.322754'),(3,'beverage','楗搧','鏋滄眮/鍐疯悆/椴滄Θ',1,45,'2026-02-19 12:28:54.322754','2026-02-19 12:28:54.322754');
UNLOCK TABLES;
DROP TABLE IF EXISTS `role_permissions`;
CREATE TABLE `role_permissions` (
  `role_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`role_id`,`permission_id`),
  KEY `ix_role_permissions_permission_id` (`permission_id`),
  CONSTRAINT `fk_role_permissions_permission_id` FOREIGN KEY (`permission_id`) REFERENCES `permissions` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_role_permissions_role_id` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `role_permissions` WRITE;
INSERT INTO `role_permissions` VALUES (1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),(1,11),(1,12),(1,13),(1,14),(1,15),(1,16),(1,17),(1,18),(1,19),(1,20),(1,21),(1,22),(1,23),(1,24),(1,25),(1,26),(1,27),(1,28),(1,29),(1,30),(1,31),(1,32),(1,33),(1,34),(1,35),(1,36),(1,37),(1,38),(1,39);
UNLOCK TABLES;
DROP TABLE IF EXISTS `routes`;
CREATE TABLE `routes` (
  `id` int NOT NULL AUTO_INCREMENT,
  `order_id` int NOT NULL,
  `drone_id` int NOT NULL,
  `status` varchar(24) COLLATE utf8mb4_unicode_ci NOT NULL,
  `total_distance_m` double NOT NULL,
  `eta_minutes` int NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`id`),
  KEY `ix_routes_order_id` (`order_id`),
  KEY `ix_routes_drone_id` (`drone_id`),
  CONSTRAINT `fk_routes_drone_id` FOREIGN KEY (`drone_id`) REFERENCES `drones` (`id`) ON DELETE RESTRICT,
  CONSTRAINT `fk_routes_order_id` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `routes` WRITE;
INSERT INTO `routes` VALUES (1,3,4,'planned',7534.959036711552,10,'2026-02-19 13:46:49.887367','2026-02-19 13:46:49.887367');
UNLOCK TABLES;
DROP TABLE IF EXISTS `route_points`;
CREATE TABLE `route_points` (
  `id` int NOT NULL AUTO_INCREMENT,
  `route_id` int NOT NULL,
  `seq` int NOT NULL,
  `lat` double NOT NULL,
  `lng` double NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_route_points_route_seq` (`route_id`,`seq`),
  KEY `ix_route_points_route_id` (`route_id`),
  CONSTRAINT `fk_route_points_route_id` FOREIGN KEY (`route_id`) REFERENCES `routes` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `route_points` WRITE;
INSERT INTO `route_points` VALUES (1,1,1,36.726221333333335,117.15829266666667),(2,1,2,36.732442666666664,117.16358533333333),(3,1,3,36.738664,117.168878),(4,1,4,36.744885333333336,117.17417066666667),(5,1,5,36.751106666666665,117.17946333333333),(6,1,6,36.757328,117.184756),(7,1,7,36.76354933333334,117.19004866666667),(8,1,8,36.769770666666666,117.19534133333333),(9,1,9,36.775992,117.200634);
UNLOCK TABLES;
DROP TABLE IF EXISTS `user_profiles`;
CREATE TABLE `user_profiles` (
  `user_id` int NOT NULL,
  `avatar_object_key` varchar(255) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` datetime(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`user_id`),
  CONSTRAINT `fk_user_profiles_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
LOCK TABLES `user_profiles` WRITE;
UNLOCK TABLES;

SET FOREIGN_KEY_CHECKS = 1;
