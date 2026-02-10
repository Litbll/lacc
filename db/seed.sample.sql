SET NAMES utf8mb4;

-- 商品示例（避免重复）
INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '智利车厘子 2kg', 'fruit', 169.00, 320, 'cold', 4.8, 120, '新鲜直达，适合礼赠与家庭分享', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '智利车厘子 2kg');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '阳澄湖大闸蟹 8只装', 'seafood', 268.00, 120, 'cold', 4.7, 86, '鲜活保鲜，冷链直送', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '阳澄湖大闸蟹 8只装');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '三文鱼刺身 500g', 'seafood', 128.00, 210, 'cold', 4.6, 98, '深海原切，冷链锁鲜', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '三文鱼刺身 500g');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '安佳纯牛奶 12盒', 'dairy', 58.00, 500, 'normal', 4.5, 220, '日常家庭补给', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '安佳纯牛奶 12盒');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '进口黄油 250g', 'dairy', 32.50, 260, 'cold', 4.4, 75, '烘焙常备', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '进口黄油 250g');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '黑猪五花肉 1kg', 'meat', 68.00, 180, 'cold', 4.6, 140, '肉质细嫩，适合煎炒炖煮', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '黑猪五花肉 1kg');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '牛排组合 1kg', 'meat', 158.00, 140, 'frozen', 4.7, 112, '原切牛排组合', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '牛排组合 1kg');

INSERT INTO products (name, category, price, stock, cold_chain_type, rating, sales, description, image_url)
SELECT '草莓礼盒 1.5kg', 'fruit', 99.00, 260, 'cold', 4.5, 95, '颗粒饱满，香甜多汁', NULL
WHERE NOT EXISTS (SELECT 1 FROM products WHERE name = '草莓礼盒 1.5kg');

-- 无人机示例（依赖 sn_code 唯一键）
INSERT INTO drones (drone_code, sn_code, status, battery_pct, payload_capacity_kg, lat, lng, altitude_m, speed_mps, last_seen_at)
VALUES
('DR-001', 'SN-LACC-DR-0001', 'idle', 86, 2.5, 39.909, 116.397, 0, 0, NOW()),
('DR-002', 'SN-LACC-DR-0002', 'maintenance', 45, 3.0, 39.904, 116.405, 0, 0, NOW()),
('DR-003', 'SN-LACC-DR-0003', 'in_flight', 72, 2.0, 39.915, 116.389, 120, 12.5, NOW()),
('DR-004', 'SN-LACC-DR-0004', 'idle', 95, 1.8, 39.908, 116.412, 0, 0, NOW()),
('DR-005', 'SN-LACC-DR-0005', 'offline', 12, 2.2, NULL, NULL, NULL, NULL, NULL),
('DR-006', 'SN-LACC-DR-0006', 'idle', 78, 2.0, 39.913, 116.399, 0, 0, NOW()),
('DR-007', 'SN-LACC-DR-0007', 'idle', 66, 2.8, 39.906, 116.392, 0, 0, NOW()),
('DR-008', 'SN-LACC-DR-0008', 'maintenance', 38, 3.2, 39.902, 116.406, 0, 0, NOW()),
('DR-009', 'SN-LACC-DR-0009', 'in_flight', 59, 2.4, 39.918, 116.401, 110, 11.2, NOW()),
('DR-010', 'SN-LACC-DR-0010', 'idle', 91, 2.6, 39.907, 116.394, 0, 0, NOW())
ON DUPLICATE KEY UPDATE
  status = VALUES(status),
  battery_pct = VALUES(battery_pct),
  payload_capacity_kg = VALUES(payload_capacity_kg),
  lat = VALUES(lat),
  lng = VALUES(lng),
  altitude_m = VALUES(altitude_m),
  speed_mps = VALUES(speed_mps),
  last_seen_at = VALUES(last_seen_at);

-- 默认配送点（单仓库场景）
INSERT INTO delivery_points (name, address, lat, lng, capacity, temperature_min, temperature_max, status)
SELECT '济南中心冷链仓', '济南市历下区经十路 1000 号', 36.6512, 117.1201, 800, 2, 8, 'active'
WHERE NOT EXISTS (SELECT 1 FROM delivery_points WHERE address = '济南市历下区经十路 1000 号');
