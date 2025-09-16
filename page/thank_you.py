import streamlit as st
from streamlit_lottie import st_lottie  # direct import
from utils import load_lottieurl  # your helper to fetch JSON

def render():
    st.header("Thank You for Choosing Rearcart!")
    st.write("Your order was placed successfully. We appreciate your business!")

    lottie_thank_you = load_lottieurl("https://assets3.lottiefiles.com/packages/lf20_jmejybvu.json")
    if lottie_thank_you:
        st_lottie(lottie_thank_you, height=300, key="thankyou_lottie")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Continue Shopping"):
            st.session_state.page = "products"
            st.rerun()
    with col2:
        if st.button("Go to My Orders"):
            st.session_state.page = "account_page"
            st.rerun()
