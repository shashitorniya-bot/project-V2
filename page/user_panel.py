import streamlit as st
from datetime import datetime
from typing import Generator, Tuple, Any, Dict
import hashlib
from utils import show_notification, get_product_id, get_product_name, get_product_price, save_product

# ---- Generators: iterate catalog and requests safely ----
def iter_catalog() -> Generator[Any, None, None]:
    """Yield each product (object or dict) from session safely."""
    for p in st.session_state.get("products", []):
        yield p

def iter_cancellation_requests() -> Generator[Tuple[int, Dict[str, str]], None, None]:
    """Yield (order_id, request_dict) pairs for cancellation requests."""
    for oid, req in st.session_state.get("cancellation_requests", {}).items():
        try:
            yield int(oid), req
        except Exception:
            continue

def iter_return_requests() -> Generator[Tuple[int, str, Dict[str, str]], None, None]:
    """Yield (order_id, item_name, request_dict) triples for returns."""
    for oid, items in st.session_state.get("returns", {}).items():
        try:
            int_oid = int(oid)
        except Exception:
            int_oid = oid
        for item_name, req in items.items():
            yield int_oid, item_name, req

def _uniq_key(prefix: str, *parts: Any) -> str:
    """Create a unique key by hashing parts; avoids collisions with same labels."""
    raw = "|".join(str(p) for p in parts)
    digest = hashlib.md5(raw.encode("utf-8")).hexdigest()[:8]
    return f"{prefix}_{digest}"

# ---- UI ----
def render():
    st.header("User Panel")
    if st.button("Back to Products"):
        st.session_state.page = "products"
        st.rerun()

    # ---------- Add / Update Product ----------
    st.subheader("Add or Update Product")
    options = ["New Product"]
    id_by_label: Dict[str, int] = {}
    for prod in iter_catalog():
        pid = get_product_id(prod)
        label = f"{get_product_name(prod)} (ID: {pid})"
        options.append(label)
        id_by_label[label] = pid

    selected_label = st.selectbox("Select Product to Update", options)
    selected_id = id_by_label.get(selected_label)
    default_name = ""
    default_price = 0.0
    default_category = ""
    if selected_id:
        prod = next((p for p in st.session_state.get("products", []) if get_product_id(p) == selected_id), None)
        if prod:
            default_name = get_product_name(prod)
            try:
                default_price = float(get_product_price(prod))
            except Exception:
                default_price = 0.0
            default_category = getattr(prod, "category", prod.get("category", "")) if hasattr(prod, "category") else prod.get("category", "")

    with st.form("product_form"):
        name = st.text_input("Product Name", value=default_name)
        price = st.number_input("Price (in USD)", min_value=0.0, step=0.01, value=default_price)
        category = st.text_input("Category", value=default_category)
        uploaded_file = st.file_uploader("Upload Product Image (optional for updates)", type=["jpg", "jpeg", "png"])
        submitted = st.form_submit_button("Save Product")
        if submitted:
            if name.strip() and category.strip():
                save_product(selected_id, name.strip(), float(price), category.strip(), uploaded_file)
                st.rerun()
            else:
                st.warning("Please fill all required fields.")
    st.markdown("---")

    # ---------- Manage Cancellation Requests ----------
    st.subheader("Manage Cancellation Requests")
    any_cancel = False
    for row_idx, (order_id, req) in enumerate(iter_cancellation_requests()):
        any_cancel = True
        st.write(f"**Order ID: {order_id}**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"Reason: {req.get('reason','')}")
        with col2:
            st.write(f"Status: {req.get('status','Pending')}")
        with col3:
            current_status = req.get("status", "Pending")
            options_status = ["Pending", "Approved", "Rejected"]
            key_select = _uniq_key("cancel_status", order_id, row_idx)
            new_status = st.selectbox(
                "Update Status",
                options_status,
                index=options_status.index(current_status) if current_status in options_status else 0,
                key=key_select
            )
            key_apply = _uniq_key("apply_cancel_status", order_id, row_idx)
            if st.button("Apply", key=key_apply):
                from data import get_db_connection, init_session_state  # Moved inside to avoid circular import
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE cancellation_requests SET status=%s WHERE order_id=%s",
                        (new_status, order_id)
                    )
                    conn.commit()
                    conn.close()
                    init_session_state() # Refresh
                    show_notification(f"Updated cancellation status for Order {order_id} to {new_status}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error updating status: {str(e)}")
        st.markdown("---")
    if not any_cancel:
        st.info("No cancellation requests yet.")
    st.markdown("---")

    # ---------- Manage Return Requests ----------
    st.subheader("Manage Return Requests")
    any_returns = False
    for row_idx, (order_id, item_name, req) in enumerate(iter_return_requests()):
        any_returns = True
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"{item_name} - Reason: {req.get('reason','')}")
        with col2:
            st.write(f"Status: {req.get('status','Pending')}")
        with col3:
            current_status = req.get("status", "Pending")
            options_status = ["Pending", "Approved", "Rejected"]
            key_select = _uniq_key("status", order_id, item_name, row_idx)
            new_status = st.selectbox(
                "Update Status",
                options_status,
                index=options_status.index(current_status) if current_status in options_status else 0,
                key=key_select
            )
            key_apply = _uniq_key("apply_status", order_id, item_name, row_idx)
            if st.button("Apply", key=key_apply):
                from data import get_db_connection, init_session_state  # Moved inside to avoid circular import
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "UPDATE returns SET status=%s WHERE order_id=%s AND item_name=%s",
                        (new_status, order_id, item_name)
                    )
                    conn.commit()
                    conn.close()
                    init_session_state() # Refresh
                    show_notification(f"Updated status for {item_name} to {new_status}")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error updating status: {str(e)}")
        st.markdown("---")
    if not any_returns:
        st.info("No return requests yet.")
