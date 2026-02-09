-- 增量迁移：用户扩展信息（头像等）
-- 适用场景：已有数据库，不想 down -v 重建时。

SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS `user_profiles` (
  `user_id` INT NOT NULL,
  `avatar_object_key` VARCHAR(255) NULL,
  `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (`user_id`),
  CONSTRAINT `fk_user_profiles_user_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

