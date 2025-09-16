import streamlit as st
from utils import show_notification
import hashlib
from data import get_db_connection, init_session_state 
from models import User

def login(email, password):
    email_lower = email.lower().strip()
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    user = st.session_state.users.get(email_lower)
    ok = False
    name = ""
    if user and hasattr(user, "check_password"):
        ok = user.check_password(password)
        name = getattr(user, "name", "")
    elif isinstance(user, dict):
        ok = user and user.get("hashed_password") == hashed_pw
        name = user.get("name", "") if user else ""
    if ok:
        st.session_state.user = email_lower
        st.session_state.user_profile = {
            "email": email_lower,
            "name": name
        }
        st.session_state.page = "products"
        show_notification(f"Logged in as {email_lower}")
        st.rerun()
    else:
        st.warning("Invalid email or password. If you haven't registered, please sign up.")

def register(name, email, password, confirm_password):
    email_lower = email.lower().strip()
    if email_lower in st.session_state.users:
        st.warning("This email is already registered.")
        return
    if password != confirm_password:
        st.warning("Passwords do not match.")
        return
    if not name.strip() or not email_lower or not password.strip():
        st.warning("All fields are required.")
        return
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (email, name, hashed_password) VALUES (%s, %s, %s)",
            (email_lower, name.strip(), hashed_pw)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        st.error(f"Error registering user: {str(e)}")
        return

    st.session_state.users[email_lower] = User(email_lower, name.strip(), hashed_pw)
    init_session_state()  
    login(email_lower, password) 

def logout():
    st.session_state.user = None
    st.session_state.page = "login"
    show_notification("Logged out successfully.")
    st.rerun()

def deactivate_account():
    st.session_state.user = None
    st.session_state.page = "landing"
    show_notification("Account deactivated. You can log in again to reactivate.")

def delete():
    email = st.session_state.user
    if not email:
        return

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE email = %s", (email,))
        cursor.execute("DELETE FROM orders WHERE user_email = %s", (email,))
        cursor.execute("DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE user_email = %s)", (email,))
        cursor.execute("DELETE FROM returns WHERE order_id IN (SELECT order_id FROM orders WHERE user_email = %s)", (email,))
        cursor.execute("DELETE FROM coupons WHERE user_email = %s", (email,))
        cursor.execute("DELETE FROM cancelled_orders WHERE user_email = %s", (email,))
        cursor.execute("DELETE FROM cancellation_requests WHERE order_id IN (SELECT order_id FROM orders WHERE user_email = %s)", (email,))
        conn.commit()
        conn.close()
    except Exception as e:
        st.error(f"Error deleting account: {str(e)}")
        return

    # Clear session_state
    st.session_state.user = None
    st.session_state.user_profile = {}
    st.session_state.orders = []
    st.session_state.coupons = []
    st.session_state.cart = {}
    st.session_state.wishlist = {}
    st.session_state.returns = {}
    if email in st.session_state.users:
        del st.session_state.users[email]
    init_session_state()  
    st.session_state.page = "landing"
    show_notification("Account deleted. All data cleared.")
    st.rerun()
