import streamlit as st
from modules.orders import place_order, TIME_SLOTS, get_slot_load
from modules.menu import get_menu
from utils.ui import item_tag, require_customer


def render():
    require_customer()
    st.markdown("# 🛒 Place Order")
    st.markdown("---")

    u = st.session_state.user
    cart = st.session_state.cart

    # Cart section
    st.markdown("### Your Cart")
    if not cart:
        st.info("Your cart is empty. Go to Menu to add items.")
        all_items = get_menu()
        st.markdown("#### Quick Add")
        quick_items = [i for i in all_items if i["quick_prep"]][:6]
        cols = st.columns(3)
        for idx, item in enumerate(quick_items):
            with cols[idx % 3]:
                tags = item_tag("⚡ Quick", "green")
                if item["popular"]: tags += item_tag("🔥", "orange")
                st.markdown(f"""
                <div class="card">
                    <b>{item['name']}</b> — <span style='color:#f97316'>₹{item['price']}</span><br>
                    {tags}
                </div>""", unsafe_allow_html=True)
                if st.button(f"+ Add", key=f"qa_{item['id']}"):
                    st.session_state.cart.append(item)
                    st.rerun()
        return

    total = sum(i["price"] for i in cart)
    max_prep = max(i["prep_time"] for i in cart)
    item_names = ", ".join(i["name"] for i in cart)

    cols = st.columns([3, 1])
    with cols[0]:
        for item in cart:
            st.markdown(f"""
            <div class="card">
                <b>{item['name']}</b> · <span style='color:#f97316'>₹{item['price']}</span>
                <span style='color:#64748b;font-size:0.8rem'> · {item['prep_time']} min prep</span>
            </div>""", unsafe_allow_html=True)
    with cols[1]:
        st.markdown(f"""
        <div class="metric-card" style='margin-top:0'>
            <div class="metric-val">₹{total:.0f}</div>
            <div class="metric-label">Total</div>
        </div>""", unsafe_allow_html=True)
        if st.button("🗑️ Clear Cart"):
            st.session_state.cart = []
            st.rerun()

    st.markdown("---")
    st.markdown("### Delivery Options")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Select Time Slot")
        slot_info = []
        for slot in TIME_SLOTS:
            load_label, _ = get_slot_load(slot)
            color = "slot-low" if load_label == "Low" else ("slot-med" if load_label == "Medium" else "slot-high")
            slot_info.append(f"{slot} [{load_label}]")

        selected_display = st.radio("Available slots", slot_info)
        selected_slot = selected_display.split(" [")[0]
        load_label, _ = get_slot_load(selected_slot)

        load_colors = {"Low": "🟢", "Medium": "🟡", "High": "🔴"}
        st.markdown(f"**Load:** {load_colors[load_label]} {load_label}")

    with col2:
        st.markdown("#### Delivery Location")
        st.info(f"📍 Your default: **{u['location']}**")
        use_default = st.checkbox("Use my saved location", value=True)
        if use_default:
            location = u["location"]
        else:
            from pages.login import LOCATIONS
            location = st.selectbox("Choose location", LOCATIONS)

        st.markdown("#### Packaging")
        eco = st.checkbox("🌿 Eco-friendly packaging (+₹2)", value=True)
        if eco:
            st.markdown("<small style='color:#4ade80'>Reduces plastic waste. Every order counts!</small>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Summary")

    # Preview ETA
    from modules.orders import calculate_eta, get_or_create_cluster
    est_cluster_id = f"{location.replace(' ', '_')}_{selected_slot.replace(' ', '').replace(':', '')}"
    est_eta = calculate_eta(max_prep, selected_slot, 1)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""<div class="metric-card"><div class="metric-val">{est_eta}</div><div class="metric-label">Est. ETA (min)</div></div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="metric-card"><div class="metric-val">₹{total + (2 if eco else 0):.0f}</div><div class="metric-label">Final Amount</div></div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="metric-card"><div class="metric-val">{selected_slot}</div><div class="metric-label">Delivery Slot</div></div>""", unsafe_allow_html=True)

    st.markdown("")
    if st.button("✅ Confirm Order", use_container_width=True):
        final_price = total + (2 if eco else 0)
        item_ids = [i["id"] for i in cart]
        cluster_id, eta = place_order(
            u["id"], item_ids, item_names, final_price,
            selected_slot, location, eco, max_prep
        )
        st.session_state.cart = []
        st.success(f"🎉 Order placed! Cluster: `{cluster_id}` · ETA: {eta} min")
        st.balloons()


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
