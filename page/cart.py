import streamlit as st
from utils import (
    convert_to_inr,
    get_image_path,
    show_notification,
    buy_cart,
    iter_cart_items,
    get_product_id,
    get_product_name,
    get_product_price,
)

def render():
    st.header("Cart Details")

    if st.button("Back to Products"):
        st.session_state.page = "products"
        st.rerun()

    cart = st.session_state.get("cart", {})
    if not cart:
        st.info("Your cart is empty.")
        return

    total = 0.0

    # Stream items via generator for robustness
    found_any = False
    for prod, qty in iter_cart_items():
        found_any = True
        pid = get_product_id(prod)
        name = get_product_name(prod)
        price = get_product_price(prod)

        col1, col2, col3, col4, col5 = st.columns([1, 2, 1, 1, 1])

        with col1:
            # get_image_path handles object or dict input
            st.image(get_image_path(prod), width=75)
        with col2:
            st.write(name or "Unnamed")
        with col3:
            st.write(f"Price: {convert_to_inr(price)}")
        with col4:
            qty_new = st.number_input(
                "Quantity",
                min_value=0,
                value=int(qty),
                key=f"cart_qty_{pid}"
            )
            if qty_new == 0:
                # Remove item if quantity becomes zero
                st.session_state.cart.pop(pid, None)
                st.rerun()
            else:
                st.session_state.cart[pid] = int(qty_new)
        with col5:
            subtotal = price * st.session_state.cart.get(pid, 0)
            st.write(f"Subtotal: {convert_to_inr(subtotal)}")
            total += subtotal

    # If generator yielded nothing (all IDs stale), clear cart
    if not found_any:
        st.session_state.cart.clear()
        st.info("Your cart had unavailable items and has been cleared.")
        return

    st.markdown("---")
    st.write(f"**Total:** {convert_to_inr(total)}")

    if st.button("Proceed to Checkout"):
        if total == 0:
            st.warning("Your cart is empty. Please add items before proceeding to checkout.")
        else:
            # buy_cart is decorator-backed in upgraded utils
            buy_cart()
            st.session_state.page = "thank_you"
            st.rerun()

    if st.button("Clear Cart"):
        st.session_state.cart.clear()
        show_notification("Cart cleared!")
        st.rerun()
