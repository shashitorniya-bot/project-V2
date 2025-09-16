import streamlit as st
from auth import deactivate_account, delete
from utils import show_notification, is_returnable, request_return, convert_to_inr
from datetime import datetime, timedelta

RETURN_REASONS = [
    "Damaged item",
    "Wrong item delivered",
    "Item not as described",
    "Quality issues",
    "Found better price",
    "Changed my mind",
    "Other",
]

# ---- Safe access helpers (object or dict) ----
def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)

def _ensure_list(val):
    return val if isinstance(val, list) else []

# ---- Business rules ----
def is_cancellable(order_date_str):
    try:
        order_dt = datetime.strptime(order_date_str, "%Y-%m-%d %H:%M:%S")
        return datetime.now() - order_dt <= timedelta(hours=24)
    except Exception:
        return False

def submit_cancellation_request(order_id, reason):
    from data import get_db_connection, init_session_state  # Moved inside to avoid circular import
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        requested_on = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO cancellation_requests (order_id, status, requested_on, reason) VALUES (%s, %s, %s, %s)",
            (order_id, "Pending", requested_on, reason)
        )
        conn.commit()
        conn.close()
        init_session_state()  # Refresh
        show_notification(f"Cancellation request for Order {order_id} submitted!")
    except Exception as e:
        st.error(f"Error submitting cancellation: {str(e)}")

# ---- UI ----
def render():
    st.header("My Account")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["Profile", "Orders", "Coupons", "Help Center"])

    # ---- Profile ----
    with tab1:
        st.subheader("Profile Info")
        profile = st.session_state.get("user_profile", {})
        st.write(f"**Name:** {profile.get('name', 'Not set')}")
        st.write(f"**Email:** {profile.get('email', 'Not set')}")
        with st.form("edit_profile_form"):
            name = st.text_input("Name", value=profile.get("name", ""))
            if st.form_submit_button("Save"):
                if not name.strip():
                    st.warning("Name cannot be empty!")
                else:
                    profile["name"] = name.strip()
                    st.session_state.user_profile = profile
                    # Optional: Save to DB if you add a profile table
                    show_notification("Profile updated successfully!")
                    st.rerun()
        st.subheader("Manage Account")
        if st.button("Deactivate Account"):
            if st.checkbox("Confirm Deactivation", key="confirm_deactivate"):
                deactivate_account()
        if st.button("Delete Account"):
            if st.checkbox("Confirm Deletion (Irreversible)", key="confirm_delete"):
                delete()

    # ---- Orders ----
    with tab2:
        st.subheader("Your Orders")
        orders = st.session_state.get("orders", [])
        if not orders:
            st.info("No orders placed yet.")
        else:
            for idx, order in enumerate(orders):
                order_id = _get(order, "order_id", idx + 1)
                order_date = _get(order, "date", "1970-01-01 00:00:00")
                total_usd = float(_get(order, "total", 0.0))
                address = _get(order, "address", "N/A")
                payment_method = _get(order, "payment_method", "N/A")
                payment_details = _get(order, "payment_details", None)
                is_order_cancellable = is_cancellable(order_date)
                is_order_returnable = is_returnable(order_date)
                st.markdown(f"### Order ID: {order_id} (Date: {order_date})")
                items = _ensure_list(_get(order, "items", []))
                if not items:
                    st.write("No items found in this order.")
                else:
                    for item_idx, item in enumerate(items):
                        name = _get(item, "name", "Unnamed")
                        qty = int(_get(item, "quantity", 1))
                        price = float(_get(item, "price", 0.0))
                        subtotal = float(_get(item, "subtotal", price * qty))
                        c1, c2, c3, c4 = st.columns(4)
                        c1.write(f"{name} (Qty: {qty})")
                        c2.write(convert_to_inr(price))
                        c3.write("Eligible for return" if is_order_returnable else "Return Closed")
                        current_returns = st.session_state.get("returns", {})
                        item_status = current_returns.get(order_id, {}).get(name)
                        if item_status:
                            c4.write(f"Return status: {item_status.get('status', 'Pending')}")
                        elif is_order_returnable:
                            with c4.expander("Request Return"):
                                reason_key = f"return_reason_{order_id}_{item_idx}"
                                reason = st.text_area("Reason for return", key=reason_key)
                                submit_key = f"submit_return_{order_id}_{item_idx}"
                                if st.button("Submit Return Request", key=submit_key):
                                    if not reason.strip():
                                        st.warning("Return reason cannot be empty.")
                                    else:
                                        request_return(order_id, name, reason.strip())
                                        st.rerun()
                st.markdown(f"**Order Total:** {convert_to_inr(total_usd)}")
                st.write(f"**Shipping Address:** {address}")
                st.write(f"**Payment Method:** {payment_method}")
                if payment_details:
                    st.write("**Payment Details:**")
                    for key, val in (payment_details.items() if isinstance(payment_details, dict) else []):
                        st.write(f"- {str(key).capitalize()}: {val}")
                if is_order_cancellable:
                    current_req = st.session_state.get("cancellation_requests", {}).get(order_id)
                    if current_req:
                        st.info(f"Cancellation Request: {current_req.get('status','Pending')}\nReason: {current_req.get('reason','')}")
                    else:
                        with st.expander("Request Order Cancellation"):
                            cancel_reason_key = f"cancel_reason_{order_id}"
                            cancel_reason = st.text_area("Reason for cancellation", key=cancel_reason_key)
                            submit_cancel_key = f"submit_cancel_{order_id}"
                            if st.button("Submit Cancellation Request", key=submit_cancel_key):
                                if not cancel_reason.strip():
                                    st.warning("Cancellation reason required.")
                                else:
                                    submit_cancellation_request(order_id, cancel_reason.strip())
                                    st.rerun()
                else:
                    st.write("Order cancellation period has expired.")
                st.markdown("---")

        # Cancelled orders
        st.subheader("Cancelled Orders")
        cancelled_orders = st.session_state.get("cancelled_orders", [])
        if cancelled_orders:
            for cidx, cancelled in enumerate(cancelled_orders):
                coid = _get(cancelled, "order_id", f"X{cidx+1}")
                cdate = _get(cancelled, "cancelled_on", "N/A")
                ctotal = float(_get(cancelled, "total", 0.0))
                st.markdown(f"### Cancelled Order ID: {coid} (Cancelled on: {cdate})")
                st.write(f"Order Date: {_get(cancelled, 'date', 'N/A')}")
                st.write(f"Total: {convert_to_inr(ctotal)}")
                for item in _ensure_list(_get(cancelled, "items", [])):
                    st.write(f"- {_get(item,'name','Unnamed')} (Qty: {int(_get(item,'quantity',1))}), Price: {convert_to_inr(float(_get(item,'price',0.0)))}")
                st.markdown("---")
        else:
            st.info("No cancelled orders.")

    # ---- Coupons ----
    with tab3:
        st.subheader("Coupons")
        coupon_code = st.text_input("Enter coupon code")
        if st.button("Apply Coupon"):
            if coupon_code and coupon_code not in st.session_state.get("coupons", []):
                from data import get_db_connection, init_session_state  # Moved inside
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO coupons (code, user_email) VALUES (%s, %s)",
                        (coupon_code, st.session_state.user)
                    )
                    conn.commit()
                    conn.close()
                    init_session_state()  # Refresh coupons
                    st.success(f"Coupon {coupon_code} applied.")
                except Exception as e:
                    st.error(f"Error applying coupon: {str(e)}")
            else:
                st.warning("Invalid or already used coupon.")
        if st.session_state.get("coupons"):
            st.write("Applied coupons:")
            for c in st.session_state.coupons:
                st.write(f"- {c}")
        else:
            st.info("No coupons applied.")

    # ---- Help Center ----
    with tab4:
        st.subheader("Help Center")
        st.write("For support, contact us at support@rearcart.com or call +1-123-456-7890.")
        st.write("### FAQs")
        st.write("- How to track my order? Use the order ID in Orders tab.")
        st.write("- Return policy: Returns are accepted within 7 days after delivery.")
        st.write("- Cancellation policy: Orders are cancellable within 24 hours after placement.")
