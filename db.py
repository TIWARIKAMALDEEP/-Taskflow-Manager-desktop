# ============================================================
# db.py — MySQL connection + all raw queries
# ============================================================
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


# ── Connection factory ──────────────────────────────────────
def get_connection():
    """Return a live mysql connection or raise RuntimeError."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        raise RuntimeError(f"Database connection failed: {e}")


def initialise_database():
    """Create the DB + tables if they don't exist yet."""
    try:
        # Connect without specifying the database first
        cfg = {k: v for k, v in DB_CONFIG.items() if k != "database"}
        conn = mysql.connector.connect(**cfg)
        cur  = conn.cursor()

        cur.execute("CREATE DATABASE IF NOT EXISTS task_manager "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cur.execute("USE task_manager")

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id         INT AUTO_INCREMENT PRIMARY KEY,
                username   VARCHAR(80)  NOT NULL UNIQUE,
                password   VARCHAR(255) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id          INT AUTO_INCREMENT PRIMARY KEY,
                user_id     INT          NOT NULL,
                title       VARCHAR(200) NOT NULL,
                description TEXT,
                deadline    DATETIME,
                status      ENUM('Pending','Completed') DEFAULT 'Pending',
                priority    ENUM('Low','Medium','High') DEFAULT 'Medium',
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
                            ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        conn.commit()
        cur.close()
        conn.close()
        return True, "Database initialised successfully."
    except Error as e:
        return False, str(e)


# ── User queries ────────────────────────────────────────────
def create_user(username: str, hashed_password: str):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password) VALUES (%s, %s)",
        (username, hashed_password),
    )
    conn.commit()
    user_id = cur.lastrowid
    cur.close(); conn.close()
    return user_id


def get_user_by_username(username: str):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


# ── Task queries ────────────────────────────────────────────
def insert_task(user_id, title, description, deadline, priority):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        INSERT INTO tasks (user_id, title, description, deadline, priority)
        VALUES (%s, %s, %s, %s, %s)
    """, (user_id, title, description, deadline, priority))
    conn.commit()
    task_id = cur.lastrowid
    cur.close(); conn.close()
    return task_id


def fetch_tasks(user_id, status_filter=None, search=None,
                sort_by="deadline"):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)

    sql    = "SELECT * FROM tasks WHERE user_id = %s"
    params = [user_id]

    if status_filter and status_filter != "All":
        sql += " AND status = %s"
        params.append(status_filter)

    if search:
        sql += " AND (title LIKE %s OR description LIKE %s)"
        params += [f"%{search}%", f"%{search}%"]

    order_map = {
        "deadline":  "deadline ASC",
        "priority":  "FIELD(priority,'High','Medium','Low')",
        "created":   "created_at DESC",
        "title":     "title ASC",
    }
    sql += f" ORDER BY {order_map.get(sort_by, 'deadline ASC')}"

    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def update_task(task_id, title, description, deadline, priority, status):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("""
        UPDATE tasks
        SET title=%s, description=%s, deadline=%s,
            priority=%s, status=%s
        WHERE id=%s
    """, (title, description, deadline, priority, status, task_id))
    conn.commit()
    cur.close(); conn.close()


def toggle_task_status(task_id, new_status):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("UPDATE tasks SET status=%s WHERE id=%s",
                (new_status, task_id))
    conn.commit()
    cur.close(); conn.close()


def delete_task(task_id):
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    conn.commit()
    cur.close(); conn.close()


def get_task_counts(user_id):
    conn = get_connection()
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT
            COUNT(*)                                      AS total,
            SUM(status = 'Completed')                    AS completed,
            SUM(status = 'Pending')                      AS pending,
            SUM(status='Pending' AND deadline < NOW())   AS overdue
        FROM tasks WHERE user_id=%s
    """, (user_id,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return row


def export_tasks_to_csv(user_id, filepath):
    import csv
    tasks = fetch_tasks(user_id)
    if not tasks:
        return False, "No tasks to export."
    fieldnames = ["id","title","description","deadline",
                  "status","priority","created_at"]
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames,
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(tasks)
    return True, f"Exported {len(tasks)} tasks."