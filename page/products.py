import streamlit as st
import datetime
from utils import (
    add_to_cart,
    toggle_wishlist,
    calculate_average_rating,
    get_image_path,
    get_base64_image,
    convert_to_inr,
    initiate_buy_now,
)

def iter_filtered_products(search, selected_category, min_price, max_price):
    """Generator to yield products matching filters."""
    s = (search or "").lower()
    for prod in st.session_state.products:
        # OOP: prod has attributes and get_price()
        if s in prod.name.lower() or s in prod.category.lower():
            if selected_category == "All" or prod.category == selected_category:
                price = prod.get_price()
                if min_price <= price <= max_price:
                    yield prod

def filter_products(search, selected_category, min_price, max_price):
    """Returns list of filtered products from generator."""
    return list(iter_filtered_products(search, selected_category, min_price, max_price))

def _avg_rating_for_product(prod):
    """Compute average rating safely; returns 0.0 if no reviews or bad data."""
    reviews = getattr(prod, "reviews", None)
    if not reviews:
        return 0.0
    try:
        return float(calculate_average_rating(reviews))
    except Exception:
        return 0.0

def render():
    search = st.text_input("Search products...", "")
    unique_categories = sorted({prod.category for prod in st.session_state.products})

    selected_category = st.selectbox("Filter by Category", ["All"] + unique_categories)

    # Collect prices robustly
    prices = []
    for prod in st.session_state.products:
        try:
            p = prod.get_price()
            if isinstance(p, (int, float)):
                prices.append(float(p))
        except Exception:
            continue

    if not prices:
        min_price = 0.0
        max_price = 1000.0
        st.info("No products available for price filtering. Showing default range.")
    else:
        min_price = float(min(prices))
        max_price = float(max(prices))

    if min_price >= max_price:
        max_price = min_price + 1.0
        st.info("All products have the same price. Price filter is limited.")

    # Keep slider types consistent
    price_range = st.slider(
        "Filter by Price Range",
        float(min_price),
        float(max_price),
        (float(min_price), float(max_price)),
        step=10.0,  # float to match min/max
    )

    rating_filter_options = ["All", "4★ & above", "3★ & above", "2★ & above", "1★ & above"]
    selected_rating_filter = st.radio("Customer Ratings", rating_filter_options, horizontal=True)

    rating_threshold_map = {
        "All": 1,
        "4★ & above": 4,
        "3★ & above": 3,
        "2★ & above": 2,
        "1★ & above": 1,
    }
    rating_threshold = rating_threshold_map[selected_rating_filter]

    # First filter by search/category/price
    filtered_products = filter_products(search, selected_category, price_range[0], price_range[1])

    # Optional toggle: include unrated items in rating filter
    include_unrated = False
    if selected_rating_filter != "All":
        include_unrated = st.toggle("Include unrated items", value=False)

    # Apply rating threshold to product list
    if selected_rating_filter != "All":
        def passes_rating(prod):
            reviews = getattr(prod, "reviews", None)
            if not reviews:
                return include_unrated
            return _avg_rating_for_product(prod) >= rating_threshold

        filtered_products = [p for p in filtered_products if passes_rating(p)]

    # Recommended based on wishlist categories
    st.subheader("Recommended for You")
    if st.session_state.wishlist:
        wish_categories = {
            prod.category
            for pid in st.session_state.wishlist
            for prod in st.session_state.products
            if prod.id == pid
        }
        recommendations = [
            prod
            for prod in st.session_state.products
            if prod.category in wish_categories and prod.id not in st.session_state.wishlist
        ][:3]
        for rec in recommendations:
            st.write(rec.name)

    # Featured products display
    st.subheader("Featured Products")
    featured_products = st.session_state.products[:10]
    html_content = '<div class="horizontal-scroll">'
    for prod in featured_products:
        img_path = get_image_path({'image': getattr(prod, "image", None), 'name': prod.name})
        base64_img = get_base64_image(img_path)
        img_src = f"data:image/png;base64,{base64_img}" if base64_img != "https://via.placeholder.com/150?text=No+Image" else base64_img
        html_content += f'<div><img src="{img_src}" alt="{prod.name}"><div class="caption">{prod.name} - {convert_to_inr(prod.get_price())}</div></div>'
    html_content += '</div>'
    st.markdown(html_content, unsafe_allow_html=True)

    # Product catalog display
    st.header("Product Catalog")
    if not filtered_products:
        st.info("No products match the selected filters. Try lowering the rating or including unrated items.")
        return

    for prod in filtered_products:
        # Ensure reviews attribute exists
        if not hasattr(prod, 'reviews') or prod.reviews is None:
            prod.reviews = []
        st.markdown("---")
        st.image(get_image_path({'image': getattr(prod, "image", None), 'name': prod.name}), width=300)

        avg_rating_full = _avg_rating_for_product(prod)
        st.markdown(
            f"**{prod.name}**  \n"
            f"*({prod.category})*  \n"
            f"{convert_to_inr(prod.get_price())}  \n"
            f"Avg Rating: {avg_rating_full:.1f} ⭐"
        )

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.button("Add to Cart", key=f"cart_{prod.id}", on_click=add_to_cart, args=(prod.id,))
        with col2:
            st.button("Buy Now", key=f"buy_now_{prod.id}", on_click=initiate_buy_now, args=(prod.id, False))
        with col3:
            if getattr(prod, "unbox_available", False):
                def check_unbox_availability(prod_id=prod.id):
                    st.success("Unbox 20% is available!")
                    initiate_buy_now(prod_id, True)
                st.button("Unbox (20% off)", key=f"unbox_{prod.id}", on_click=check_unbox_availability)
        with col4:
            heart_label = "♥" if prod.id in st.session_state.wishlist else "♡"
            st.button(heart_label, key=f"wish_{prod.id}", on_click=toggle_wishlist, args=(prod.id,))

        # Reviews section with rating filter visualization
        filtered_reviews = [r for r in prod.reviews if r.get('rating', 0) >= rating_threshold] if selected_rating_filter != "All" else list(prod.reviews)
        avg_rating = calculate_average_rating(filtered_reviews) if filtered_reviews else 0
        with st.expander(f"Reviews ({len(filtered_reviews)}) - Avg: {avg_rating:.1f}"):
            if filtered_reviews:
                for review in sorted(filtered_reviews, key=lambda r: r.get('date', ''), reverse=True):
                    st.markdown(f"**{review.get('user','Anonymous')}** ({review.get('rating',0)} ⭐) - {review.get('date','')}")
                    st.write(review.get('comment',''))
                    st.markdown("---")
            else:
                st.info("No reviews matching selected filter.")

            if st.session_state.user:
                with st.form(f"review_form_{prod.id}"):
                    rating = st.slider("Rating", 1, 5, 3, key=f"rating_{prod.id}")
                    comment = st.text_area("Comment", key=f"comment_{prod.id}")
                    submitted = st.form_submit_button("Submit")
                    if submitted and comment:
                        new_review = {
                            "user": st.session_state.user,
                            "rating": rating,
                            "comment": comment,
                            "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                        }
                        prod.reviews.append(new_review)
                        from data import save_json
                        save_json("products.json", st.session_state.products)
                        from utils import show_notification
                        show_notification("Review submitted!")
                        st.rerun()
            else:
                st.warning("Log in to leave a review.")
