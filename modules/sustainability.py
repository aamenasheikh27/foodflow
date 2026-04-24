from modules.orders import get_all_orders, get_all_clusters


def compute_sustainability():
    orders = get_all_orders()
    clusters = get_all_clusters()

    total_orders = len(orders)
    eco_orders = sum(1 for o in orders if o["eco_packaging"])
    clustered = sum(c["order_count"] for c in clusters if c["order_count"] > 1)
    trips_saved = sum(max(0, c["order_count"] - 1) for c in clusters)

    eco_rate = (eco_orders / total_orders * 100) if total_orders else 0
    cluster_rate = (clustered / total_orders * 100) if total_orders else 0
    green_score = int((eco_rate * 0.5) + (cluster_rate * 0.5))

    co2_saved_kg = round(trips_saved * 0.21, 2)  # avg 0.21kg CO2 per delivery trip

    return {
        "total_orders": total_orders,
        "eco_orders": eco_orders,
        "eco_rate": round(eco_rate, 1),
        "trips_saved": trips_saved,
        "cluster_rate": round(cluster_rate, 1),
        "green_score": green_score,
        "co2_saved_kg": co2_saved_kg,
        "clusters_active": len(clusters),
    }
