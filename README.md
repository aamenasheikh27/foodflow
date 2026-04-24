# FoodFlow

Peak-time optimized food delivery prototype for campuses and office zones.

## Fixed version notes
- Customer users now see only customer pages: My Dashboard, Menu, Place Order, My Orders.
- Company/admin users now see only backend pages: Company Dashboard and Analytics.
- Streamlit `pages/` files now render correctly even if opened directly from Streamlit's multipage sidebar.
- Analytics and backend dashboards are protected by admin-only access.

## Demo logins
Customer: `demo` / `demo123`

Company/Admin: `company` / `admin123`

New registered accounts are always customer accounts.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Features
- Register/login with session state
- Customer food ordering flow
- Smart menu with quick/popular/veg tags
- Time-slot selection with load level
- Cluster assignment by location + time slot
- ETA simulation
- Eco packaging tracking
- Customer order history
- Company operations dashboard
- Admin-only analytics dashboard
