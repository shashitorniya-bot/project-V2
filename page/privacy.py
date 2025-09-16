import streamlit as st

def render():
    st.header("Privacy Policy")
    st.write("At Rearcart, we value your privacy. This policy outlines how we collect, use, and protect your personal information. We do not share your data with third parties without consent.")
    st.write("For more details, please review our full policy terms.")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()
