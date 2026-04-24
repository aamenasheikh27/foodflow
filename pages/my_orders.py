import streamlit as st
from modules.orders import get_user_orders
from utils.ui import require_customer


def render():
    require_customer()
    st.markdown("# 📦 My Orders")
    st.markdown("---")

    u = st.session_state.user
    orders = get_user_orders(u["id"])

    if not orders:
        st.info("No orders yet. Head over to Menu to get started!")
        return

    st.markdown(f"**{len(orders)} total orders**")
    st.markdown("")

    for o in orders:
        status_color = "#4ade80" if o["status"] == "Confirmed" else "#fbbf24"
        eco_badge = '<span style="color:#4ade80;font-size:0.75rem"> 🌿 Eco Packaging</span>' if o["eco_packaging"] else ""

        st.markdown(f"""
        <div class="card">
            <div style='display:flex;justify-content:space-between;align-items:center'>
                <b style='font-size:1rem'>{o['item_names']}</b>
                <span style='color:#f97316;font-weight:700'>₹{o['total_price']}</span>
            </div>
            <div style='margin:6px 0'>
                <span style='color:#94a3b8;font-size:0.82rem'>
                    📍 {o['location']} &nbsp;·&nbsp; 🕐 {o['time_slot']} &nbsp;·&nbsp; 🗂️ Cluster: <b style='color:#e2e8f0'>{o['cluster_id']}</b>
                </span>
            </div>
            <div>
                <span style='color:{status_color};font-size:0.8rem'>● {o['status']}</span>
                &nbsp;·&nbsp;
                <span style='color:#94a3b8;font-size:0.8rem'>ETA: {o['eta_minutes']} min</span>
                &nbsp;·&nbsp;
                <span style='color:#64748b;font-size:0.75rem'>{o['placed_at'][:16]}</span>
                {eco_badge}
            </div>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
