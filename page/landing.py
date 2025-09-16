import streamlit as st
from streamlit_lottie import st_lottie  # Direct import fixes ImportError
from utils import load_lottieurl  # Reuse existing helper

def render():
    # Hero section
    st.markdown("""
    <div class="landing-container">
        <h1 class="landing-title">Welcome to Rearcart</h1>
        <p class="landing-subtitle">Discover amazing products, add to your cart or wishlist, and enjoy seamless shopping. Log in to get started!</p>
        <div class="landing-features">
            <div class="landing-feature">
                <div class="landing-feature-icon">🛒</div>
                <div class="landing-feature-title">Wide Selection</div>
                <div class="landing-feature-description">Electronics, Furniture, Fashion, and more.</div>
            </div>
            <div class="landing-feature">
                <div class="landing-feature-icon">💳</div>
                <div class="landing-feature-title">Secure Payments</div>
                <div class="landing-feature-description">Easy checkout with multiple options.</div>
            </div>
            <div class="landing-feature">
                <div class="landing-feature-icon">📦</div>
                <div class="landing-feature-title">Fast Delivery</div>
                <div class="landing-feature-description">Get your orders quickly and reliably.</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Lottie animation (safe load)
    lottie_shopping = load_lottieurl("https://assets5.lottiefiles.com/packages/lf20_1pxqjqps.json")
    if lottie_shopping:
        st_lottie(lottie_shopping, height=200, key="landing_lottie")
    else:
        st.info("Animation could not be loaded right now.")

    # Button styling (kept as-is)
    st.markdown("""
    <style>
        div.stButton > button {
            background-color: #ffa726;
            color: white;
            font-weight: 700;
            font-size: 1.25rem;
            padding: 12px 40px;
            border: none;
            border-radius: 30px;
            cursor: pointer;
            box-shadow: 0 5px 15px rgba(255,167,38,0.6);
            transition: background-color 0.5s ease, box-shadow 0.3s ease;
            display: block;
            margin: 0 auto;
        }
        div.stButton > button:hover {
            background-color: #fb8c00;
            box-shadow: 0 7px 20px rgba(251,140,0,0.8);
        }
    </style>
    """, unsafe_allow_html=True)

    # Primary CTA
    if st.button("Go to Login"):
        st.session_state.page = "login"
        st.rerun()
