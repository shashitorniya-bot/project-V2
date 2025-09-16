import streamlit as st
from data import init_session_state, migrate_json_to_db
init_session_state()
migrate_json_to_db()  


import streamlit.components.v1 as components
from utils import show_notification
from auth import logout
from page import landing, login, products, buy_now, user_panel, account, cart, wishlist, thank_you, team, about, contact, privacy, terms, faq
import components as comp




with open("styles.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


st.markdown(
    f"""
    <div style="background-color:#1976d2; padding:1em 2em; border-radius:5px; display:flex; justify-content:space-between; align-items:center;">
      <span style="color:white; font-size:1.5em; font-weight:bold;">Rearcart</span>
      <span style="display:flex; align-items:center;">
        <span style="margin-right:1em; color:white;">❤️ {len(st.session_state.wishlist)}</span>
        <span style="margin-right:1em; color:white;">🛒 {len(st.session_state.cart)}</span>
        {f"<span style='color:white;'>Welcome, {st.session_state.user}</span>" if st.session_state.user else ""}
      </span>
    </div>
    """,
    unsafe_allow_html=True
)


if st.session_state.notification:
    st.success(st.session_state.notification)
    st.session_state.notification = None


if st.session_state.page not in ["landing", "login"]:
    comp.sidebar()


if "page" in st.query_params:
    new_page = st.query_params["page"][0] if isinstance(st.query_params["page"], list) else st.query_params["page"]
    if new_page in ["about", "contact", "privacy", "terms", "faq", "team"]:
        st.session_state.page = new_page
    st.query_params.clear()
    st.rerun()

page = st.session_state.page
if page == "landing":
    landing.render()
elif page == "login":
    login.render()
elif page == "products":
    products.render()
elif page == "buy_now_checkout":
    buy_now.render()
elif page == "user_panel":
    user_panel.render()
elif page == "account_page":
    account.render()
elif page == "cart_page":
    cart.render()
elif page == "wishlist_page":
    wishlist.render()
elif page == "thank_you":
    thank_you.render()
elif page == "team":
    team.render()
elif page == "about":
    about.render()
elif page == "contact":
    contact.render()
elif page == "privacy":
    privacy.render()
elif page == "terms":
    terms.render()
elif page == "faq":
    faq.render()


if page not in ["landing", "login"]:
    comp.footer()
