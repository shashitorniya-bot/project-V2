import streamlit as st

def render():
    st.header("Terms & Conditions")
    st.write("By using Rearcart, you agree to our terms of service. This includes guidelines on purchases, returns, and user conduct.")
    st.write("Please read the full terms for detailed information.")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()
