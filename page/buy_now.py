import streamlit as st
from typing import Generator, Tuple, Any, Dict
from utils import (
    convert_to_inr, get_image_path, show_notification, process_buy_now,
    get_product_id, get_product_name, get_product_price,
    requires_login
)

# -------- Generator: single-product resolver (lazy, robust) --------
def iter_selected_product() -> Generator[Tuple[Any, int], None, None]:
    """ Yields a single (product, quantity) tuple for the current buy_now selection. Supports Product objects or dicts, returns quantity=1 by design. """
    prod_id = st.session_state.get("buy_now_prod_id")
    if prod_id is None:
        return
    products = st.session_state.get("products", [])
    prod = next((p for p in products if get_product_id(p) == prod_id), None)
    if prod is not None:
        yield prod, 1

@requires_login
def render():
    # Resolve current selection via generator
    item = next(iter_selected_product(), None)
    if item is None:
        st.session_state.page = "products"
        st.rerun()

    prod, qty = item
    prod_id = get_product_id(prod)  # Explicitly define prod_id here to avoid scope issues
    name = get_product_name(prod)
    base_price = get_product_price(prod)
    is_unbox = st.session_state.get("is_unbox", False)
    price = round(base_price * 0.8, 2) if is_unbox else base_price

    st.header("Unbox Checkout (20% Off)" if is_unbox else "Checkout")

    # Order Summary
    st.subheader("Order Summary")
    st.image(get_image_path(prod), width=200)
    st.write(f"**Product:** {name}")
    st.write(f"**Quantity:** {qty}")
    st.write(f"**Original Price:** {convert_to_inr(base_price)}")
    if is_unbox:
        st.write(f"**Discounted Price (20% off):** {convert_to_inr(price)}")
    st.write(f"**Total:** {convert_to_inr(price)}")

    # Promises
    st.subheader("Our Promises")
    st.markdown("""
        - Secure Payments
        - Fast Delivery
        - Easy Returns
    """)

    # Address and Payment
    address = st.text_input("Shipping Address")
    payment_method = st.selectbox("Payment Method", ["Credit Card", "PayPal", "Cash on Delivery"])
    # Payment details based on method (simplified)
    payment_details = {}
    if payment_method == "Credit Card":
        payment_details["card_number"] = st.text_input("Card Number")
        payment_details["expiry"] = st.text_input("Expiry Date")
    elif payment_method == "PayPal":
        payment_details["paypal_email"] = st.text_input("PayPal Email")

    if st.button("Confirm Purchase"):
        if not address:
            st.warning("Please enter shipping address.")
        elif prod_id is None:  # Extra safety check
            st.error("Product ID not found. Please try again.")
        else:
            process_buy_now(prod_id, address, payment_method, payment_details)
            st.session_state.page = "thank_you"
            st.rerun()
