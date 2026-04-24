import streamlit as st
from modules.auth import is_admin


def require_login():
    if "user" not in st.session_state or st.session_state.user is None:
        st.warning("Please login to continue.")
        st.stop()


def require_admin():
    require_login()
    if not is_admin(st.session_state.user):
        st.error("Company/admin access only.")
        st.stop()


def require_customer():
    require_login()
    if is_admin(st.session_state.user):
        st.error("Customer ordering pages are not available for company accounts.")
        st.stop()


def apply_style():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Syne:wght@400;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
    h1, h2, h3 { font-family: 'Syne', sans-serif; font-weight: 800; }
    .card { background: #1a1a2e; border: 1px solid #2d2d4e; border-radius: 12px; padding: 1rem 1.2rem; margin-bottom: 0.8rem; }
    .card:hover { border-color: #f97316; transition: 0.2s; }
    .tag { display: inline-block; padding: 2px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; margin-right: 4px; }
    .tag-green { background: #14532d; color: #86efac; }
    .tag-orange { background: #7c2d12; color: #fed7aa; }
    .tag-blue { background: #1e3a5f; color: #93c5fd; }
    .tag-red { background: #7f1d1d; color: #fca5a5; }
    .metric-card { background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); border: 1px solid #2d2d4e; border-radius: 12px; padding: 1.2rem; text-align: center; }
    .metric-val { font-size: 2rem; font-weight: 800; color: #f97316; font-family: 'Syne', sans-serif; }
    .metric-label { font-size: 0.8rem; color: #94a3b8; margin-top: 0.2rem; }
    [data-testid="stSidebar"] { background: #0f0f1a; border-right: 1px solid #2d2d4e; }
    .stButton > button { background: #f97316; color: white; border: none; border-radius: 8px; font-weight: 600; font-family: 'Space Grotesk', sans-serif; }
    .stButton > button:hover { background: #ea6c0a; }
    </style>
    """, unsafe_allow_html=True)


def metric_card(label, value, suffix=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{value}{suffix}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def item_tag(text, color="blue"):
    return f'<span class="tag tag-{color}">{text}</span>'
