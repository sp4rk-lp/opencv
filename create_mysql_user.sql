-- 为盲水印系统创建专用数据库用户
-- 在 MySQL 命令行中执行以下 SQL

-- 方法 1: 创建无密码用户（仅限开发环境）
DROP USER IF EXISTS 'blindtest'@'localhost';
CREATE USER 'blindtest'@'localhost' IDENTIFIED BY '';
GRANT ALL PRIVILEGES ON blindtest_db.* TO 'blindtest'@'localhost';
FLUSH PRIVILEGES;

-- 方法 2: 创建带密码的用户（推荐）
-- DROP USER IF EXISTS 'blindtest'@'localhost';
-- CREATE USER 'blindtest'@'localhost' IDENTIFIED BY 'your_secure_password';
-- GRANT ALL PRIVILEGES ON blindtest_db.* TO 'blindtest'@'localhost';
-- FLUSH PRIVILEGES;

-- 验证用户权限
SELECT User, Host FROM mysql.user WHERE User = 'blindtest';
SHOW GRANTS FOR 'blindtest'@'localhost';
