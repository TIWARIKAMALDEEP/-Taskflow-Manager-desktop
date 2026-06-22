# ============================================================
# config.py — Database credentials & app constants
# ============================================================

# config.py

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "1234",
    "database": "task_manager"
}

APP_NAME = "Task Manager"

COLORS = {
    "bg":         "#222831",
    "primary":    "#00ADB5",
    "secondary":  "#393E46",
    "accent":     "#00ADB5",
    "accent2":    "#007A82",
    "text":       "#EEEEEE",
    "text_muted": "#AAAAAA",
    "card":       "#2D3340",
    "card_hover": "#353B48",
    "border":     "#444C5C",
    "sidebar":    "#1A1E26",
    "success":    "#4CAF50",
    "danger":     "#FF4C4C",
    "warning":    "#FFA500",
    "overdue":    "#FF6B6B",
    "high":       "#FF4C4C",
    "medium":     "#FFA500",
    "low":        "#4CAF50",
}
# SQL to create tables (run once)
CREATE_TABLES_SQL = """
CREATE DATABASE IF NOT EXISTS task_manager;
USE task_manager;

CREATE TABLE IF NOT EXISTS users (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80)  NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL,
    title       VARCHAR(200) NOT NULL,
    description TEXT,
    deadline    DATETIME,
    status      ENUM('Pending','Completed') DEFAULT 'Pending',
    priority    ENUM('Low','Medium','High') DEFAULT 'Medium',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""