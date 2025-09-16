import streamlit as st
import os
from PIL import Image
import datetime
import base64
from datetime import timedelta
import hashlib
import requests
from typing import Iterable, Dict, Any, Generator, Tuple, Optional, Callable
import json  


DEFAULT_INR_RATE = 83  

#Decorators
def requires_login(func: Callable):
    """Guard actions that require an authenticated user."""
    def wrapper(*args, **kwargs):
        if not st.session_state.get("user"):
            st.warning("Please login first.")
            st.session_state.page = "login"
            st.rerun()
        return func(*args, **kwargs)
    return wrapper

def audit_action(action_name: str):
    """Lightweight audit logger to session; extend to file/db if needed."""
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            logs = st.session_state.setdefault("audit_logs", [])
            logs.append({
                "action": action_name,
                "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "user": st.session_state.get("user"),
            })
            return func(*args, **kwargs)
        return wrapper
    return decorator

# Formatting & Media
def convert_to_inr(amount, rate=None):
    rate = rate if rate is not None else DEFAULT_INR_RATE
    return f"₹{amount * float(rate):,.2f}"

def resize_image(image_path: str, target_size=(300, 300)):
    if image_path and os.path.exists(image_path):
        try:
            with Image.open(image_path) as img:
                img = img.convert("RGB")
                img.thumbnail(target_size)
                new_img = Image.new("RGB", target_size, (255, 255, 255))
                new_img.paste(
                    img,
                    ((target_size[0] - img.width) // 2, (target_size[1] - img.height) // 2),
                )
                new_img.save(image_path)
        except Exception as e:
            st.error(f"Error resizing image {image_path}: {str(e)}")

def get_base64_image(image_path: str) -> str:
    default_image = "https://via.placeholder.com/150?text=No+Image"
    if image_path and os.path.exists(image_path):
        try:
            with open(image_path, "rb") as img_file:
                return base64.b64encode(img_file.read()).decode()
        except Exception as e:
            st.error(f"Error loading image: {str(e)}")
            return default_image
    return default_image

def safe_image_path(path: Optional[str]) -> str:
    if path and os.path.exists(path):
        return path
    return "https://via.placeholder.com/150?text=No+Image"

def get_image_path(prod: Any) -> str:
    default_image = "https://via.placeholder.com/150?text=No+Image"
    if hasattr(prod, "image"):
        image_path = getattr(prod, "image", None)
        name = getattr(prod, "name", "")
    else:
        image_path = prod.get("image") if isinstance(prod, dict) else None
        name = prod.get("name", "") if isinstance(prod, dict) else ""
    if image_path and os.path.exists(image_path):
        try:
            Image.open(image_path).verify()
            return image_path
        except Exception as e:
            st.error(f"Error loading image for {name}: {str(e)}")
            return default_image
    elif image_path:
        st.error(f"Image file not found for {name}: {image_path}")
        return default_image
    return default_image


def show_notification(msg: str):
    st.session_state.notification = msg

def calculate_average_rating(reviews: Iterable[Dict[str, Any]]) -> float:
    reviews = list(reviews) if reviews else []
    if not reviews:
        return 0.0
    ratings = [min(5.0, max(0.0, float(r.get("rating", 0)))) for r in reviews]
    return sum(ratings) / len(ratings)

def is_returnable(order_date_str: str) -> bool:
    try:
        order_dt = datetime.datetime.strptime(order_date_str, "%Y-%m-%d %H:%M:%S")
        return datetime.datetime.now() - order_dt <= timedelta(days=7)
    except Exception:
        return False

# Dual-type access helpers
def get_product_price(prod: Any) -> float:
    if hasattr(prod, "get_price"):
        return float(prod.get_price())
    if isinstance(prod, dict):
        return float(prod.get("price", 0))
    return 0.0

def get_product_id(prod: Any) -> Optional[int]:
    if hasattr(prod, "id"):
        return getattr(prod, "id")
    if isinstance(prod, dict):
        return prod.get("id")
    return None

def get_product_name(prod: Any) -> str:
    if hasattr(prod, "name"):
        return getattr(prod, "name")
    if isinstance(prod, dict):
        return prod.get("name", "")
    return ""

# Generator
def iter_cart_items() -> Generator[Tuple[Any, int], None, None]:
    products = st.session_state.get("products", [])
    cart = st.session_state.get("cart", {})
    for pid, qty in list(cart.items()):
        prod = next((p for p in products if get_product_id(p) == pid), None)
        if prod is None:
            continue
        yield prod, int(qty)

# State-changing operations (with decorators)
@requires_login
@audit_action("request_return")
def request_return(order_id: int, item_name: str, reason: str):
    from data import get_db_connection, init_session_state  # Local import
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        requested_on = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO returns (order_id, item_name, reason, status, requested_on) VALUES (%s, %s, %s, %s, %s)",
            (order_id, item_name, reason.strip(), "Pending", requested_on)
        )
        conn.commit()
        conn.close()
        init_session_state()  # Refresh returns
        show_notification(f"Return requested for {item_name} (Reason: {reason})")
    except Exception as e:
        st.error(f"Error requesting return: {str(e)}")

@audit_action("add_to_cart")
def add_to_cart(prod_id: int):
    st.session_state.setdefault("cart", {})
    st.session_state.cart[prod_id] = st.session_state.cart.get(prod_id, 0) + 1
    show_notification("Added to Cart!")

@audit_action("toggle_wishlist")
def toggle_wishlist(prod_id: int):
    st.session_state.setdefault("wishlist", {})
    if prod_id in st.session_state.wishlist:
        del st.session_state.wishlist[prod_id]
        show_notification("Removed from Wishlist!")
    else:
        st.session_state.wishlist[prod_id] = 1
        show_notification("Added to Wishlist!")

@requires_login
@audit_action("save_product")
def save_product(prod_id: Optional[int], name: str, price: float, category: str, uploaded_file):
    from data import get_db_connection, init_session_state  # Local import
    try:
        image_path = None
        if uploaded_file is not None:
            os.makedirs("assets", exist_ok=True)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            file_extension = os.path.splitext(uploaded_file.name)[1]
            image_path = f"assets/{name.replace(' ', '_')}_{timestamp}{file_extension}"
            with open(image_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            resize_image(image_path)

        conn = get_db_connection()
        cursor = conn.cursor()
        if prod_id:
            cursor.execute(
                "UPDATE products SET name=%s, price=%s, category=%s, image=%s WHERE id=%s",
                (name, price, category, image_path, prod_id)
            )
        else:
            cursor.execute(
                "INSERT INTO products (name, price, category, image) VALUES (%s, %s, %s, %s)",
                (name, price, category, image_path)
            )
            prod_id = cursor.lastrowid
        conn.commit()
        conn.close()
        init_session_state()
        show_notification(f"Product '{name}' {'updated' if prod_id else 'added'} successfully!")
    except Exception as e:
        st.error(f"Error saving product: {str(e)}")

@requires_login
@audit_action("buy_cart")
def buy_cart():
    from data import get_db_connection, init_session_state  # Local import
    try:
        cart = st.session_state.get("cart", {})
        if not cart:
            show_notification("Cart is empty!")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
    
        cursor.execute(
            "INSERT INTO orders (user_email, total, date) VALUES (%s, %s, %s)",
            (st.session_state.user, 0.0, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        order_id = cursor.lastrowid
        total_usd = 0.0
        for prod, qty in iter_cart_items():
            pid = get_product_id(prod)
        
            cursor.execute("SELECT price FROM products WHERE id = %s", (pid,))
            result = cursor.fetchone()
            price = float(result['price']) if result else 0.0
            subtotal = price * qty
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price, subtotal) VALUES (%s, %s, %s, %s, %s)",
                (order_id, pid, qty, price, subtotal)
            )
            total_usd += subtotal
        # Update total
        cursor.execute("UPDATE orders SET total = %s WHERE order_id = %s", (total_usd, order_id))
        conn.commit()
        conn.close()
        st.session_state["cart"] = {}
        init_session_state() 
        show_notification("Order placed successfully!")
    except Exception as e:
        st.error(f"Error placing order: {str(e)}")

@requires_login
def initiate_buy_now(prod_id: int, is_unbox: bool = False):
    st.session_state.buy_now_prod_id = prod_id
    st.session_state.is_unbox = is_unbox
    st.session_state.page = "buy_now_checkout"

@requires_login
@audit_action("process_buy_now")
def process_buy_now(prod_id: int, address: str, payment_method: str, payment_details: Dict[str, Any]):
    from data import get_db_connection, init_session_state  # Local import
    try:
    
        is_unbox = st.session_state.get("is_unbox", False)

        products = st.session_state.get("products", [])
        prod = next((p for p in products if get_product_id(p) == prod_id), None)
        if not prod:
            show_notification("Product not found!")
            return

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (user_email, total, date, address, payment_method, payment_details, is_unbox) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (st.session_state.user, 0.0, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             address, payment_method, json.dumps(payment_details), is_unbox)
        )
        order_id = cursor.lastrowid
        
        cursor.execute("SELECT price FROM products WHERE id = %s", (prod_id,))
        result = cursor.fetchone()
        base_price = float(result['price']) if result else 0.0
        price = base_price * 0.8 if is_unbox else base_price
        cursor.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price, subtotal) VALUES (%s, %s, %s, %s, %s)",
            (order_id, prod_id, 1, price, price)
        )
        
        cursor.execute("UPDATE orders SET total = %s WHERE order_id = %s", (price, order_id))
        conn.commit()
        conn.close()
        init_session_state() 
        show_notification(f"Purchased {get_product_name(prod)} successfully!")
    except Exception as e:
        st.error(f"Error processing buy now: {str(e)}")

def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()
