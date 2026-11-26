-- ====================================================================
-- Project: Personal Expense and Budget Tracker
-- Subject: Software Engineering and System Design (SESD)
-- Database Architecture: MySQL Relational Database Schema
-- Database Name: personal_expense_tracker
-- Character Set: utf8mb4 (Full Unicode support including emojis)
-- ====================================================================

-- Step 1: Create Database if not exists
CREATE DATABASE IF NOT EXISTS `personal_expense_tracker`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `personal_expense_tracker`;

-- Step 2: Drop existing tables in reverse dependency order (safe script execution)
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `budgets`;
DROP TABLE IF EXISTS `expenses`;
DROP TABLE IF EXISTS `income`;
DROP TABLE IF EXISTS `categories`;
DROP TABLE IF EXISTS `users`;
SET FOREIGN_KEY_CHECKS = 1;

-- ====================================================================
-- Table 1: users
-- Purpose: Stores user authentication credentials, profile information,
--          and personal application preferences.
-- ====================================================================
CREATE TABLE `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL UNIQUE,
    `email` VARCHAR(120) NOT NULL UNIQUE,
    `password_hash` VARCHAR(255) NOT NULL,
    `full_name` VARCHAR(100) NOT NULL,
    `currency` VARCHAR(10) NOT NULL DEFAULT '$',
    `monthly_budget_limit` DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    `theme_preference` VARCHAR(10) NOT NULL DEFAULT 'light',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_users_email` (`email`),
    INDEX `idx_users_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================================
-- Table 2: categories
-- Purpose: Stores expense and income categories. System defaults have
--          user_id = NULL and is_default = TRUE. User-created custom
--          categories are linked to specific users.
-- ====================================================================
CREATE TABLE `categories` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NULL,
    `name` VARCHAR(50) NOT NULL,
    `type` ENUM('expense', 'income') NOT NULL DEFAULT 'expense',
    `icon` VARCHAR(50) NOT NULL DEFAULT 'fa-tags',
    `color` VARCHAR(20) NOT NULL DEFAULT '#4f46e5',
    `is_default` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_categories_user`
        FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX `idx_categories_user_type` (`user_id`, `type`),
    INDEX `idx_categories_is_default` (`is_default`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================================
-- Table 3: expenses
-- Purpose: Records all individual user expense transactions.
-- ====================================================================
CREATE TABLE `expenses` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `category_id` INT NOT NULL,
    `title` VARCHAR(150) NOT NULL,
    `amount` DECIMAL(12, 2) NOT NULL,
    `date` DATE NOT NULL,
    `payment_method` VARCHAR(50) NOT NULL DEFAULT 'Cash',
    `description` TEXT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_expenses_user`
        FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_expenses_category`
        FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX `idx_expenses_user_date` (`user_id`, `date`),
    INDEX `idx_expenses_category` (`category_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================================
-- Table 4: income
-- Purpose: Records all earnings and income streams for users.
-- ====================================================================
CREATE TABLE `income` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `category_id` INT NULL,
    `source_title` VARCHAR(150) NOT NULL,
    `amount` DECIMAL(12, 2) NOT NULL,
    `date` DATE NOT NULL,
    `payment_method` VARCHAR(50) NOT NULL DEFAULT 'Bank Transfer',
    `description` TEXT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_income_user`
        FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_income_category`
        FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`)
        ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX `idx_income_user_date` (`user_id`, `date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================================
-- Table 5: budgets
-- Purpose: Tracks monthly overall spending limits or category-specific
--          spending targets with 80% warning and 100% exceeded thresholds.
-- ====================================================================
CREATE TABLE `budgets` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `category_id` INT NULL, -- NULL indicates overall monthly budget
    `month` TINYINT UNSIGNED NOT NULL, -- 1 to 12
    `year` SMALLINT UNSIGNED NOT NULL, -- e.g. 2026
    `amount` DECIMAL(12, 2) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_budgets_user`
        FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_budgets_category`
        FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `chk_budget_month` CHECK (`month` BETWEEN 1 AND 12),
    INDEX `idx_budgets_user_period` (`user_id`, `year`, `month`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ====================================================================
-- Step 3: Insert Standard Default System Categories
-- ====================================================================

-- Default Expense Categories
INSERT INTO `categories` (`user_id`, `name`, `type`, `icon`, `color`, `is_default`) VALUES
(NULL, 'Food & Dining', 'expense', 'fa-utensils', '#f97316', TRUE),
(NULL, 'Transportation', 'expense', 'fa-car', '#3b82f6', TRUE),
(NULL, 'Education', 'expense', 'fa-graduation-cap', '#8b5cf6', TRUE),
(NULL, 'Shopping', 'expense', 'fa-bag-shopping', '#ec4899', TRUE),
(NULL, 'Entertainment', 'expense', 'fa-film', '#eab308', TRUE),
(NULL, 'Healthcare', 'expense', 'fa-heart-pulse', '#ef4444', TRUE),
(NULL, 'Bills & Utilities', 'expense', 'fa-file-invoice-dollar', '#06b6d4', TRUE),
(NULL, 'Travel', 'expense', 'fa-plane-departure', '#14b8a6', TRUE),
(NULL, 'Other Expense', 'expense', 'fa-ellipsis', '#64748b', TRUE);

-- Default Income Categories
INSERT INTO `categories` (`user_id`, `name`, `type`, `icon`, `color`, `is_default`) VALUES
(NULL, 'Salary', 'income', 'fa-money-bill-wave', '#10b981', TRUE),
(NULL, 'Freelance', 'income', 'fa-laptop-code', '#6366f1', TRUE),
(NULL, 'Investment', 'income', 'fa-chart-line', '#059669', TRUE),
(NULL, 'Business', 'income', 'fa-briefcase', '#0284c7', TRUE),
(NULL, 'Allowance & Gifts', 'income', 'fa-gift', '#d946ef', TRUE),
(NULL, 'Other Income', 'income', 'fa-circle-dollar-to-slot', '#64748b', TRUE);
