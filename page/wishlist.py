import streamlit as st
from utils import (
    convert_to_inr,
    get_image_path,
    show_notification,
    get_product_id,
    get_product_name,
    get_product_price,
)

def iter_wishlist_items():
    """Yield (product, qty) for valid ids in wishlist; tolerates dict or object products."""
    products = st.session_state.get("products", [])
    wishlist = st.session_state.get("wishlist", {})
    for pid, qty in list(wishlist.items()):
        prod = next((p for p in products if get_product_id(p) == pid), None)
        if not prod:
            # Drop stale id silently
            continue
        yield prod, int(qty)

def render():
    st.header("Wishlist Details")

    if st.button("Back to Products"):
        st.session_state.page = "products"
        st.rerun()

    wishlist = st.session_state.get("wishlist", {})
    if not wishlist:
        st.info("Your wishlist is empty.")
        return

    total = 0.0
    any_valid = False

    for prod, qty in iter_wishlist_items():
        any_valid = True
        pid = get_product_id(prod)
        name = get_product_name(prod)
        price = get_product_price(prod)

        col1, col2, col3, col4, col5 = st.columns([1, 2, 1, 1, 1])

        with col1:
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
                key=f"wish_qty_{pid}"
            )
            if qty_new == 0:
                st.session_state.wishlist.pop(pid, None)
                st.rerun()
            else:
                st.session_state.wishlist[pid] = int(qty_new)
        with col5:
            subtotal = price * st.session_state.wishlist.get(pid, 0)
            st.write(f"Subtotal: {convert_to_inr(subtotal)}")
            total += subtotal

    # If no valid products remained, clear and exit
    if not any_valid:
        st.session_state.wishlist.clear()
        st.info("Your wishlist had unavailable items and has been cleared.")
        return

    st.markdown("---")
    st.write(f"**Total (Wishlist Items): {convert_to_inr(total)}**")

    if st.button("Move All to Cart"):
        if not st.session_state.get("cart"):
            st.session_state["cart"] = {}
        for pid, qty in list(st.session_state.wishlist.items()):
            st.session_state.cart[pid] = st.session_state.cart.get(pid, 0) + int(qty)
        st.session_state.wishlist.clear()
        show_notification("Moved all wishlist items to cart!")
        st.rerun()
