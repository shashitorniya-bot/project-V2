import streamlit as st
from auth import login, register

def render():
    st.markdown("""
    <div class="login-container">
        <h1 class="login-title">Login or Register</h1>
        <p class="landing-subtitle">Enter your details to access your account</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="auth-form">', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        with st.form("login_form", clear_on_submit=True):
            email = st.text_input("Email", placeholder="Enter your email", key="login_email")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_password")
            submitted = st.form_submit_button("Login")
            if submitted:
                if email and password:
                    login(email, password)
                else:
                    st.warning("Please enter both email and password.")

    with tab2:
        with st.form("register_form", clear_on_submit=True):
            name = st.text_input("Full Name", placeholder="Enter your full name", key="reg_name")
            email = st.text_input("Email", placeholder="Enter your email", key="reg_email")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="reg_password")
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password", key="reg_confirm")
            submitted = st.form_submit_button("Register")
            if submitted:
                register(name, email, password, confirm_password)

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<button class="social-button google-button">Login with Google</button>', unsafe_allow_html=True)
    st.markdown('<button class="social-button facebook-button">Login with Facebook</button>', unsafe_allow_html=True)
