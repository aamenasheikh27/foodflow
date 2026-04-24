from modules.db import get_conn


def get_menu(filter_quick=False, filter_popular=False, filter_veg=None, category=None):
    conn = get_conn()
    query = "SELECT * FROM menu_items WHERE 1=1"
    params = []
    if filter_quick:
        query += " AND quick_prep=1"
    if filter_popular:
        query += " AND popular=1"
    if filter_veg is not None:
        query += " AND veg=?"
        params.append(int(filter_veg))
    if category and category != "All":
        query += " AND category=?"
        params.append(category)
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_categories():
    conn = get_conn()
    rows = conn.execute("SELECT DISTINCT category FROM menu_items ORDER BY category").fetchall()
    conn.close()
    return ["All"] + [r[0] for r in rows]


def get_item_by_id(item_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM menu_items WHERE id=?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def recommend_items(user_type):
    conn = get_conn()
    if user_type == "student":
        rows = conn.execute(
            "SELECT * FROM menu_items WHERE price <= 60 AND popular=1 LIMIT 4"
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM menu_items WHERE popular=1 LIMIT 4"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
