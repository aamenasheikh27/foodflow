import streamlit as st
from modules.menu import get_menu, get_categories
from utils.ui import item_tag, require_customer


def render():
    require_customer()
    st.markdown("# 🍽️ Menu")
    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        category = st.selectbox("Category", get_categories())
    with col2:
        filter_quick = st.checkbox("⚡ Quick Prep only")
    with col3:
        filter_popular = st.checkbox("🔥 Popular only")
    with col4:
        veg_filter = st.selectbox("Diet", ["All", "Veg", "Non-Veg"])

    veg_val = None
    if veg_filter == "Veg": veg_val = True
    elif veg_filter == "Non-Veg": veg_val = False

    items = get_menu(filter_quick=filter_quick, filter_popular=filter_popular,
                     filter_veg=veg_val, category=category)

    st.markdown(f"<small style='color:#64748b'>{len(items)} items found</small>", unsafe_allow_html=True)
    st.markdown("")

    if not items:
        st.warning("No items match your filters.")
        return

    cart = st.session_state.cart
    cart_ids = [i["id"] for i in cart]

    cols = st.columns(3)
    for idx, item in enumerate(items):
        with cols[idx % 3]:
            tags = ""
            if item["quick_prep"]: tags += item_tag("⚡ Quick", "green")
            if item["popular"]: tags += item_tag("🔥 Popular", "orange")
            tags += item_tag("🥦 Veg", "green") if item["veg"] else item_tag("🍗 Non-veg", "red")

            in_cart = item["id"] in cart_ids
            st.markdown(f"""
            <div class="card">
                <b style='font-size:1rem'>{item['name']}</b>
                <span style='float:right;color:#64748b;font-size:0.8rem'>{item['category']}</span><br>
                <small style='color:#94a3b8'>{item['description']}</small><br>
                {tags}<br>
                <span style='color:#f97316;font-weight:700;font-size:1.1rem'>₹{item['price']}</span>
                <span style='color:#64748b;font-size:0.8rem'> · {item['prep_time']}min · {item['calories']} kcal</span>
            </div>
            """, unsafe_allow_html=True)

            if in_cart:
                if st.button(f"✅ Remove", key=f"rem_{item['id']}"):
                    st.session_state.cart = [i for i in cart if i["id"] != item["id"]]
                    st.rerun()
            else:
                if st.button(f"+ Add to Cart", key=f"add_{item['id']}"):
                    st.session_state.cart.append(item)
                    st.success(f"Added {item['name']}!")
                    st.rerun()

    st.markdown("---")
    if cart:
        st.markdown(f"### 🛒 Cart ({len(cart)} items) · ₹{sum(i['price'] for i in cart):.0f}")
        if st.button("➡️ Go to Place Order"):
            st.session_state["_nav"] = "place_order"


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
