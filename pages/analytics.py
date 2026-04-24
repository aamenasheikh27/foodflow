import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from modules.orders import get_all_orders, get_all_clusters
from modules.sustainability import compute_sustainability
from utils.ui import metric_card, require_admin


def render():
    require_admin()
    st.markdown("# 📊 Analytics Dashboard")
    st.markdown("---")

    orders = get_all_orders()
    clusters = get_all_clusters()
    sus = compute_sustainability()

    if not orders:
        st.info("No data yet. Place some orders to see analytics!")
        _seed_demo_note()
        return

    # ── Sustainability Metrics ─────────────────────────────────────────────
    st.markdown("### 🌿 Sustainability Overview")
    cols = st.columns(5)
    with cols[0]: metric_card("Green Score", sus["green_score"], "%")
    with cols[1]: metric_card("Trips Saved", sus["trips_saved"])
    with cols[2]: metric_card("CO₂ Saved", sus["co2_saved_kg"], " kg")
    with cols[3]: metric_card("Eco Orders", sus["eco_orders"])
    with cols[4]: metric_card("Active Clusters", sus["clusters_active"])

    st.markdown("---")

    df = pd.DataFrame(orders)

    # ── Orders by Time Slot ────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Orders by Time Slot")
        slot_counts = df["time_slot"].value_counts().reset_index()
        slot_counts.columns = ["Slot", "Orders"]
        fig = px.bar(slot_counts, x="Slot", y="Orders",
                     color="Orders",
                     color_continuous_scale=["#1e3a5f", "#f97316"],
                     template="plotly_dark")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          showlegend=False, margin=dict(t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### Orders by Location")
        loc_counts = df["location"].value_counts().reset_index()
        loc_counts.columns = ["Location", "Orders"]
        fig2 = px.pie(loc_counts, names="Location", values="Orders",
                      color_discrete_sequence=px.colors.sequential.Oranges_r,
                      template="plotly_dark")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=10, b=10))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ── Cluster Analysis ───────────────────────────────────────────────────
    st.markdown("### 🗂️ Cluster Analysis")
    if clusters:
        df_cl = pd.DataFrame(clusters)

        col1, col2 = st.columns(2)
        with col1:
            fig3 = px.bar(df_cl, x="id", y="order_count",
                          labels={"id": "Cluster ID", "order_count": "Orders"},
                          color="order_count",
                          color_continuous_scale=["#1e3a5f", "#f97316"],
                          template="plotly_dark")
            fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               xaxis_tickangle=-30, margin=dict(t=10, b=60))
            st.plotly_chart(fig3, use_container_width=True)

        with col2:
            avg_cluster = df_cl["order_count"].mean()
            max_cluster = df_cl["order_count"].max()
            efficiency = min(100, int((avg_cluster / 8) * 100))

            fig4 = go.Figure(go.Indicator(
                mode="gauge+number",
                value=efficiency,
                title={"text": "Cluster Efficiency %", "font": {"color": "#e2e8f0"}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                    "bar": {"color": "#f97316"},
                    "bgcolor": "#1a1a2e",
                    "steps": [
                        {"range": [0, 33], "color": "#1e3a5f"},
                        {"range": [33, 66], "color": "#2d2d4e"},
                        {"range": [66, 100], "color": "#374151"},
                    ],
                },
                number={"suffix": "%", "font": {"color": "#f97316"}},
            ))
            fig4.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                               margin=dict(t=30, b=10))
            st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")

    # ── Eco Packaging ──────────────────────────────────────────────────────
    st.markdown("### 🌱 Eco Packaging Adoption")
    col1, col2 = st.columns(2)

    with col1:
        eco_data = df["eco_packaging"].value_counts().reset_index()
        eco_data["eco_packaging"] = eco_data["eco_packaging"].map({1: "Eco", 0: "Regular"})
        eco_data.columns = ["Type", "Count"]
        fig5 = px.pie(eco_data, names="Type", values="Count",
                      color_discrete_map={"Eco": "#4ade80", "Regular": "#475569"},
                      template="plotly_dark")
        fig5.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=10, b=10))
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.markdown("#### Sustainability Summary")
        st.markdown(f"""
        <div class="card" style='margin-top:1rem'>
            <div style='margin-bottom:0.8rem'>
                <b>🌿 Eco Adoption Rate</b><br>
                <div style='background:#2d2d4e;border-radius:8px;height:12px;margin-top:6px'>
                    <div style='background:#4ade80;width:{sus['eco_rate']}%;height:12px;border-radius:8px'></div>
                </div>
                <small style='color:#94a3b8'>{sus['eco_rate']}%</small>
            </div>
            <div>
                <b>🚗 Clustering Efficiency</b><br>
                <div style='background:#2d2d4e;border-radius:8px;height:12px;margin-top:6px'>
                    <div style='background:#f97316;width:{sus['cluster_rate']}%;height:12px;border-radius:8px'></div>
                </div>
                <small style='color:#94a3b8'>{sus['cluster_rate']}%</small>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="card" style='margin-top:0.8rem'>
            <b>🌍 Environmental Impact</b><br>
            <span style='color:#4ade80;font-size:1.4rem;font-weight:700'>{sus['co2_saved_kg']} kg CO₂</span><br>
            <small style='color:#94a3b8'>saved through cluster deliveries</small><br><br>
            <span style='color:#f97316;font-size:1.2rem;font-weight:700'>{sus['trips_saved']}</span>
            <small style='color:#94a3b8'> delivery trips eliminated</small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Raw Orders Table ───────────────────────────────────────────────────
    st.markdown("### 📋 All Orders")
    display_cols = ["id", "item_names", "total_price", "time_slot", "location", "cluster_id", "eta_minutes", "eco_packaging", "status", "placed_at"]
    st.dataframe(df[display_cols], use_container_width=True)


def _seed_demo_note():
    st.markdown("""
    <div class="card">
        <b>💡 Demo Tip</b><br>
        Register a few users, place orders from different locations and time slots to see clustering and analytics in action.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
