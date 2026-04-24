import streamlit as st
from modules.auth import login_user, register_user

LOCATIONS = [
    "Block A - Main Campus",
    "Block B - Science Wing",
    "Hostel 1",
    "Hostel 2",
    "Library Zone",
    "Admin Block",
    "Tech Park - Zone 1",
    "Tech Park - Zone 2",
]


def render():
    st.markdown("# 🍱 FoodFlow")
    st.markdown("**Peak-time optimized food delivery for campus & office**")
    st.markdown("---")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        st.markdown("### Welcome back")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                ok, user = login_user(username, password)
                if ok:
                    st.session_state.user = user
                    st.session_state.cart = []
                    st.success("Logged in!")
                    st.rerun()
                else:
                    st.error("Invalid credentials.")

    with tab2:
        st.markdown("### Create account")
        with st.form("register_form"):
            new_user = st.text_input("Username", key="reg_u")
            new_pass = st.text_input("Password", type="password", key="reg_p")
            user_type = st.selectbox("I am a", ["student", "office", "company"])
            location = st.selectbox("My location", LOCATIONS)
            role_choice = st.selectbox("Role", ["Customer", "Company/Admin"])
            role = "admin" if role_choice == "Company/Admin" else "customer"
            submitted = st.form_submit_button("Register", use_container_width=True)
            if submitted:
                if len(new_user) < 3:
                    st.error("Username too short.")
                elif len(new_pass) < 4:
                    st.error("Password too short.")
                else:
                    ok, msg = register_user(new_user, new_pass, user_type, location, role)
                    if ok:
                        st.success(msg + " Please login.")
                    else:
                        st.error(msg)


if __name__ == "__main__":
    from modules.db import init_db
    from utils.ui import apply_style
    init_db(); apply_style(); render()
