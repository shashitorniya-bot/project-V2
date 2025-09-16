import streamlit as st
from utils import show_notification

def render():
    st.header("Contact Us")
    st.write("For any inquiries, please reach out to us at support@rearcart.com or call +1-123-456-7890.")
    with st.form("contact_form"):
        name = st.text_input("Your Name")
        email = st.text_input("Your Email")
        message = st.text_area("Your Message")
        submitted = st.form_submit_button("Send Message")
        if submitted:
            show_notification("Your message has been sent!")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()
