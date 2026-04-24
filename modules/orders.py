from modules.db import get_conn
from datetime import datetime

TIME_SLOTS = [
    "08:00 - 08:30",
    "09:00 - 09:30",
    "12:00 - 12:30",
    "13:00 - 13:30",
    "15:00 - 15:30",
    "18:00 - 18:30",
    "19:00 - 19:30",
]

MAX_CLUSTER_SIZE = 8
BASE_PREP_TIME = 10  # minutes


def get_slot_load(time_slot):
    conn = get_conn()
    count = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE time_slot=? AND DATE(placed_at)=DATE('now')",
        (time_slot,)
    ).fetchone()[0]
    conn.close()
    
    if time_slot in ["12:00 - 12:30", "13:00 - 13:30", "19:00 - 19:30"]:
        count += 15
    elif time_slot in ["09:00 - 09:30", "18:00 - 18:30"]:
        count += 5

    if count < 5:
        return "Low", 0
    elif count < 15:
        return "Medium", 5
    else:
        return "High", 10


def get_or_create_cluster(location, time_slot):
    conn = get_conn()
    cluster_id = f"{location.replace(' ', '_')}_{time_slot.replace(' ', '').replace(':', '')}"

    existing = conn.execute(
        "SELECT * FROM clusters WHERE id=?", (cluster_id,)
    ).fetchone()

    if existing:
        if existing["order_count"] >= existing["max_size"]:
            cluster_id = cluster_id + f"_v{existing['order_count'] // MAX_CLUSTER_SIZE + 1}"
            conn.execute(
                "INSERT OR IGNORE INTO clusters (id, location, time_slot, order_count) VALUES (?, ?, ?, 0)",
                (cluster_id, location, time_slot)
            )
        conn.execute(
            "UPDATE clusters SET order_count = order_count + 1 WHERE id=?",
            (cluster_id,)
        )
    else:
        conn.execute(
            "INSERT INTO clusters (id, location, time_slot, order_count) VALUES (?, ?, ?, 1)",
            (cluster_id, location, time_slot)
        )

    conn.commit()
    cluster = conn.execute("SELECT * FROM clusters WHERE id=?", (cluster_id,)).fetchone()
    conn.close()
    return cluster_id, dict(cluster)


def calculate_eta(prep_time, time_slot, cluster_size):
    _, slot_extra = get_slot_load(time_slot)
    cluster_extra = max(0, (cluster_size - 1) * 1)
    return prep_time + slot_extra + cluster_extra


def place_order(user_id, item_ids, item_names, total_price, time_slot, location, eco_packaging, max_prep_time):
    cluster_id, cluster_info = get_or_create_cluster(location, time_slot)
    eta = calculate_eta(max_prep_time, time_slot, cluster_info["order_count"])

    conn = get_conn()
    conn.execute("""
        INSERT INTO orders (user_id, item_ids, item_names, total_price, time_slot, location, cluster_id, eco_packaging, eta_minutes, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Confirmed')
    """, (user_id, json_ids(item_ids), item_names, total_price, time_slot, location, cluster_id, int(eco_packaging), eta))
    conn.commit()
    conn.close()
    return cluster_id, eta


def json_ids(ids):
    import json
    return json.dumps(ids)


def get_user_orders(user_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM orders WHERE user_id=? ORDER BY placed_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_orders():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM orders ORDER BY placed_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_clusters():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM clusters ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
