import streamlit as st

def render():
    st.header("About Us")
    st.write("Rearcart is a leading e-commerce platform offering a wide range of products in electronics, fashion, home furniture, and more. Our mission is to provide seamless shopping experiences with secure payments and fast delivery.")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()
