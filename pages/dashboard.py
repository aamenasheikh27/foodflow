import streamlit as st
import pandas as pd
import plotly.express as px
from modules.auth import is_admin
from modules.menu import recommend_items
from modules.orders import get_user_orders, get_all_orders, get_all_clusters
from modules.sustainability import compute_sustainability
from utils.ui import metric_card, item_tag, require_login, require_admin


def render():
    require_admin()
    render_company_dashboard()


def render_company_dashboard():
    st.markdown("# 🏢 Company Operations Dashboard")
    st.markdown("<small style='color:#94a3b8'>Backend view for orders, delivery clusters, time slots, and sustainability.</small>", unsafe_allow_html=True)
    st.markdown("---")
    orders = get_all_orders()
    clusters = get_all_clusters()
    sus = compute_sustainability()
    cols = st.columns(5)
    with cols[0]: metric_card("Total Orders", len(orders))
    with cols[1]: metric_card("Active Clusters", len(clusters))
    with cols[2]: metric_card("Trips Saved", sus["trips_saved"])
    with cols[3]: metric_card("CO₂ Saved", sus["co2_saved_kg"], " kg")
    with cols[4]: metric_card("Green Score", sus["green_score"], "%")
    st.markdown("---")
    if not orders:
        st.info("No operational data yet. Customer orders will appear here.")
        return
    df = pd.DataFrame(orders)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### Slot Demand")
        slot_counts = df["time_slot"].value_counts().reset_index()
        slot_counts.columns = ["Time Slot", "Orders"]
        fig = px.bar(slot_counts, x="Time Slot", y="Orders", template="plotly_dark", color="Orders", color_continuous_scale=["#1e3a5f", "#f97316"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("### Location Demand")
        loc_counts = df["location"].value_counts().reset_index()
        loc_counts.columns = ["Location", "Orders"]
        fig = px.bar(loc_counts, x="Location", y="Orders", template="plotly_dark", color="Orders", color_continuous_scale=["#1e3a5f", "#f97316"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False, xaxis_tickangle=-25)
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("### Latest Orders")
    st.dataframe(df[["id", "item_names", "total_price", "time_slot", "location", "cluster_id", "eta_minutes", "eco_packaging", "status", "placed_at"]], use_container_width=True)


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
