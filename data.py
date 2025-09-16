import streamlit as st
import json
import os
from utils import resize_image, hashlib
from models import Product, Order, User  # OOP classes
import pymysql
from streamlit import secrets


def get_db_connection():
    return pymysql.connect(
        host=secrets["db"]["host"],
        port=secrets["db"]["port"],
        user=secrets["db"]["user"],
        password=secrets["db"]["password"],
        database=secrets["db"]["database"],
        cursorclass=pymysql.cursors.DictCursor
    )


def migrate_json_to_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    users_data = load_json("users.json", {})
    for email, user in users_data.items():
        cursor.execute(
            "INSERT IGNORE INTO users (email, name, hashed_password) VALUES (%s, %s, %s)",
            (email, user["name"], user["hashed_password"])
        )
    products_data = load_json("products.json", [])
    for p in products_data:
        cursor.execute(
            "INSERT IGNORE INTO products (id, name, price, category, image, unbox_available) VALUES (%s, %s, %s, %s, %s, %s)",
            (p["id"], p["name"], p["price"], p["category"], p["image"], p.get("unbox_available", False))
        )
        
        for r in p.get("reviews", []):
            cursor.execute(
                "INSERT IGNORE INTO reviews (product_id, rating, comment) VALUES (%s, %s, %s)",
                (p["id"], r["rating"], r.get("comment", ""))
            )


    orders_data = load_json("orders.json", [])
    for o in orders_data:
        
        user_email = st.session_state.get("user", "test@example.com") 
        cursor.execute(
            "INSERT IGNORE INTO orders (order_id, user_email, total, date, address, payment_method, payment_details, is_unbox) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            (o["order_id"], user_email, o["total"], o["date"], o.get("address", "N/A"),
             o.get("payment_method", "N/A"), json.dumps(o.get("payment_details", {})), o.get("is_unbox", False))
        )
    
        for item in o.get("items", []):
            cursor.execute(
                "INSERT IGNORE INTO order_items (order_id, product_id, quantity, price, subtotal) VALUES (%s, %s, %s, %s, %s)",
                (o["order_id"], item.get("product_id", item.get("id", 0)), item["quantity"], item["price"], item["subtotal"])
            )

    returns_data = load_json("returns.json", {})
    for order_id, items in returns_data.items():
        for item_name, req in items.items():
            cursor.execute(
                "INSERT IGNORE INTO returns (order_id, item_name, reason, status, requested_on) VALUES (%s, %s, %s, %s, %s)",
                (order_id, item_name, req["reason"], req["status"], req["requested_on"])
            )

    conn.commit()
    conn.close()
    st.success("Data migrated from JSON to MySQL successfully!")


DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)


def load_json(file_name, default_data):
    file_path = os.path.join(DATA_DIR, file_name)
    if os.path.exists(file_path):
        try:
            with open(file_path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            st.error(f"Corrupted JSON in {file_name}. Resetting to defaults.")
            return default_data
    else:
        save_json(file_name, default_data)
        return default_data


def save_json(file_name, data):
    file_path = os.path.join(DATA_DIR, file_name)

    def to_plain(obj):
        if hasattr(obj, "to_dict"):
            return obj.to_dict()
        return obj

    if isinstance(data, list):
        payload = [to_plain(i) for i in data]
    elif isinstance(data, dict):
        payload = {k: to_plain(v) for k, v in data.items()}
    else:
        payload = to_plain(data)

    with open(file_path, "w") as f:
        json.dump(payload, f, indent=4)


def init_session_state():
    # Default full product list
    default_products = [
        {"id": 1, "name": "Laptop", "price": 1000, "category": "Electronics", "image": "assets/ele.png", "reviews": [], "unbox_available": True},
        {"id": 2, "name": "Sofa", "price": 250, "category": "Home & Furniture", "image": "assets/sofa.png", "reviews": [], "unbox_available": False},
        {"id": 3, "name": "Shirt", "price": 20, "category": "Fashion", "image": "assets/shirt.png", "reviews": [], "unbox_available": False},
        {"id": 4, "name": "Headphones", "price": 70, "category": "Smart Gadgets", "image": "assets/headphones.png", "reviews": [], "unbox_available": True},
        {"id": 5, "name": "Table", "price": 120, "category": "Home & Furniture", "image": "assets/table.png", "reviews": [], "unbox_available": False},
        {"id": 6, "name": "Sunscreen", "price": 600, "category": "Beauty & personal care", "image": "assets/Beauty Products.png", "reviews": [], "unbox_available": False},
        {"id": 7, "name": "electric brush", "price": 800, "category": "Electronics", "image": "assets/electric brush.png", "reviews": [], "unbox_available": False},
        {"id": 8, "name": "Hair dryer", "price": 1400, "category": "Electronics", "image": "assets/Hair dryer.png", "reviews": [], "unbox_available": False},
        {"id": 9, "name": "Smart watch", "price": 1800, "category": "Smart Gadgets", "image": "assets/Smart watch.png", "reviews": [], "unbox_available": True},
        {"id": 10, "name": "Ear buds", "price": 800, "category": "Smart Gadgets", "image": "assets/ear buds.png", "reviews": [], "unbox_available": False},
        {"id": 11, "name": "speaker", "price": 1000, "category": "Smart Gadgets", "image": "assets/speaker.png", "reviews": [], "unbox_available": False},
        {"id": 12, "name": "sunglass", "price": 500, "category": "Fashion", "image": "assets/sunglass.png", "reviews": [], "unbox_available": False},
        {"id": 13, "name": "casio watch", "price": 1500, "category": "Fashion", "image": "assets/casio watch.png", "reviews": [], "unbox_available": False},
        {"id": 14, "name": "Wallet", "price": 500, "category": "Fashion", "image": "assets/Wallet.png", "reviews": [], "unbox_available": False},
        {"id": 15, "name": "cookwell", "price": 800, "category": "Home & Furniture", "image": "assets/cookwell.png", "reviews": [], "unbox_available": True},
        {"id": 16, "name": "Home decor", "price": 500, "category": "Home & Furniture", "image": "assets/Decor.png", "reviews": [], "unbox_available": False},
        {"id": 17, "name": "Book shelf", "price": 789, "category": "Home & Furniture", "image": "assets/bookshelf.png", "reviews": [], "unbox_available": False},
        {"id": 18, "name": "Lipstick", "price": 350, "category": "Beauty & personal care", "image": "assets/lipstick.png", "reviews": [], "unbox_available": False},
        {"id": 19, "name": "Beard oil", "price": 1350, "category": "Beauty & personal care", "image": "assets/beard oil.png", "reviews": [], "unbox_available": False},
        {"id": 20, "name": "Perfume", "price": 1350, "category": "Beauty & personal care", "image": "assets/perfume.png", "reviews": [], "unbox_available": False},
        {"id": 21, "name": "Mobile", "price": 11350, "category": "Electronics", "image": "assets/mobile.png", "reviews": [], "unbox_available": False},
    ]

    if "products" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        raw_products = cursor.fetchall()
        if not raw_products:  # Fallback if DB empty
            raw_products = load_json("products.json", default_products)
        st.session_state.products = [Product(**p) for p in raw_products]
        # Load reviews (from DB if available)
        for prod in st.session_state.products:
            cursor.execute("SELECT * FROM reviews WHERE product_id = %s", (prod.id,))
            prod.reviews = cursor.fetchall()
        conn.close()

    if "next_id" not in st.session_state:
        st.session_state.next_id = len(st.session_state.products) + 1

    default_users = {}
    default_email = "test@example.com".lower()
    default_password = "password"
    hashed_pw = hashlib.sha256(default_password.encode()).hexdigest()
    default_users[default_email] = {"hashed_password": hashed_pw, "name": "Test User"}

    if "users" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users")
        raw_users = cursor.fetchall()
        st.session_state.users = {u["email"]: User(**u) for u in raw_users}
        conn.close()

    if "orders" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        user_email = st.session_state.get("user", default_email)
        cursor.execute("SELECT * FROM orders WHERE user_email = %s", (user_email,))
        raw_orders = cursor.fetchall()
        st.session_state.orders = [Order(**o) for o in raw_orders] # OOP
        # Load items
        for order in st.session_state.orders:
            cursor.execute("SELECT * FROM order_items WHERE order_id = %s", (order.order_id,))
            order.items = cursor.fetchall()
        conn.close()

    if "returns" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM returns")
        raw_returns = cursor.fetchall()
        returns_dict = {}
        for r in raw_returns:
            order_id = r["order_id"]
            item_name = r["item_name"]
            if order_id not in returns_dict:
                returns_dict[order_id] = {}
            returns_dict[order_id][item_name] = {
                "reason": r["reason"],
                "status": r["status"],
                "requested_on": r["requested_on"]
            }
        st.session_state.returns = returns_dict
        conn.close()

    if "coupons" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        user_email = st.session_state.get("user", default_email)
        cursor.execute("SELECT code FROM coupons WHERE user_email = %s", (user_email,))
        raw_coupons = cursor.fetchall()
        st.session_state.coupons = [c["code"] for c in raw_coupons]
        conn.close()

    if "cancelled_orders" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        user_email = st.session_state.get("user", default_email)
        cursor.execute("SELECT * FROM cancelled_orders WHERE user_email = %s", (user_email,))
        raw_cancelled = cursor.fetchall()
        st.session_state.cancelled_orders = [Order(**o) for o in raw_cancelled] # Reuse Order class if applicable
        conn.close()

    if "cancellation_requests" not in st.session_state:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cancellation_requests")
        raw_requests = cursor.fetchall()
        requests_dict = {}
        for req in raw_requests:
            requests_dict[req["order_id"]] = {
                "status": req["status"],
                "requested_on": req["requested_on"],
                "reason": req["reason"]
            }
        st.session_state.cancellation_requests = requests_dict
        conn.close()

    if "cart" not in st.session_state:
        st.session_state.cart = {}

    if "wishlist" not in st.session_state:
        st.session_state.wishlist = {}

    if "user" not in st.session_state:
        st.session_state.user = None

    if "user_profile" not in st.session_state:
        st.session_state.user_profile = {}

    if "notification" not in st.session_state:
        st.session_state.notification = None

    if "page" not in st.session_state:
        st.session_state.page = "landing"

    if "buy_now_prod_id" not in st.session_state:
        st.session_state.buy_now_prod_id = None

    if "is_unbox" not in st.session_state:
        st.session_state.is_unbox = False

    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
