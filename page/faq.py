import streamlit as st

def render():
    st.header("Frequently Asked Questions")
    st.write("- **How do I reset my password?** Use the forgot password link on the login page.")
    st.write("- **What payment methods are accepted?** We accept cards, UPI, net banking, and COD.")
    st.write("- **How long does delivery take?** Typically 3-5 business days.")
    if st.button("Back"):
        st.session_state.page = "products"
        st.rerun()
