import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from modules.db import init_db
from modules.auth import is_admin
from utils.ui import apply_style

st.set_page_config(page_title="FoodFlow", page_icon="🍱", layout="wide", initial_sidebar_state="expanded")

init_db()
apply_style()

if "user" not in st.session_state:
    st.session_state.user = None
if "cart" not in st.session_state:
    st.session_state.cart = []

with st.sidebar:
    st.markdown("## 🍱 FoodFlow")
    st.markdown("---")
    if st.session_state.user:
        u = st.session_state.user
        role = "Company/Admin" if is_admin(u) else "Customer"
        st.markdown(f"👤 **{u['username']}**")
        st.markdown(f"<small style='color:#94a3b8'>{role} · {u['user_type'].capitalize()} · {u['location']}</small>", unsafe_allow_html=True)
        st.markdown("---")
        if is_admin(u):
            page = st.radio("Company Panel", ["🏢 Company Dashboard", "📊 Analytics"])
        else:
            page = st.radio("Navigate", ["🍽️ Menu", "🛒 Place Order", "📦 My Orders"])
        st.markdown("---")
        if st.button("Logout"):
            st.session_state.user = None
            st.session_state.cart = []
            st.rerun()
    else:
        page = "🔐 Login"
        st.markdown("<small style='color:#64748b'>Please login to continue</small>", unsafe_allow_html=True)
        st.markdown("---")
        st.caption("Customer demo: demo / demo123")
        st.caption("Company demo: company / admin123")

if page == "🔐 Login" or st.session_state.user is None:
    from pages import login
    login.render()
elif page == "🏢 Company Dashboard":
    from pages import dashboard
    dashboard.render()
elif page == "🍽️ Menu":
    from pages import menu
    menu.render()
elif page == "🛒 Place Order":
    from pages import place_order
    place_order.render()
elif page == "📦 My Orders":
    from pages import my_orders
    my_orders.render()
elif page == "📊 Analytics":
    from pages import analytics
    analytics.render()
