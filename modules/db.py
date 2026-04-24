import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "foodflow.db")
MENU_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "menu.json")


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _column_exists(cursor, table, column):
    cursor.execute(f"PRAGMA table_info({table})")
    return any(row[1] == column for row in cursor.fetchall())


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            user_type TEXT NOT NULL,
            location TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'customer',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    if not _column_exists(c, "users", "role"):
        c.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'")

    c.execute("""
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            prep_time INTEGER,
            calories INTEGER,
            popular INTEGER DEFAULT 0,
            quick_prep INTEGER DEFAULT 0,
            veg INTEGER DEFAULT 1,
            description TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            item_ids TEXT,
            item_names TEXT,
            total_price REAL,
            time_slot TEXT,
            location TEXT,
            cluster_id TEXT,
            eco_packaging INTEGER DEFAULT 0,
            eta_minutes INTEGER,
            status TEXT DEFAULT 'Pending',
            placed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS clusters (
            id TEXT PRIMARY KEY,
            location TEXT,
            time_slot TEXT,
            order_count INTEGER DEFAULT 0,
            max_size INTEGER DEFAULT 8,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    c.execute("SELECT COUNT(*) FROM menu_items")
    if c.fetchone()[0] == 0:
        with open(MENU_PATH, encoding="utf-8") as f:
            items = json.load(f)
        for item in items:
            c.execute("""
                INSERT OR IGNORE INTO menu_items (id, name, category, price, prep_time, calories, popular, quick_prep, veg, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (item["id"], item["name"], item["category"], item["price"], item["prep_time"], item["calories"], int(item["popular"]), int(item["quick_prep"]), int(item["veg"]), item["description"]))

    from modules.auth import hash_pw
    c.execute("""
        INSERT OR IGNORE INTO users (username, password, user_type, location, role)
        VALUES (?, ?, ?, ?, ?)
    """, ("company", hash_pw("admin123"), "company", "FoodFlow Operations", "admin"))
    c.execute("""
        INSERT OR IGNORE INTO users (username, password, user_type, location, role)
        VALUES (?, ?, ?, ?, ?)
    """, ("demo", hash_pw("demo123"), "student", "Block A - Main Campus", "customer"))

    conn.commit()
    conn.close()
