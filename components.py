import streamlit as st
from auth import logout

def sidebar():
    st.sidebar.title("🏠 Home")
    if st.sidebar.button("Go to Products", key="nav_products"):
        st.session_state.page = "products"

    st.sidebar.title("👤 My Account")
    if st.sidebar.button("View Account", key="nav_account"):
        st.session_state.page = "account_page"

    st.sidebar.title("🛒 Your Cart")
    if st.sidebar.button("View Cart", key="nav_cart"):
        st.session_state.page = "cart_page"

    st.sidebar.title("❤️ Your Wishlist")
    if st.sidebar.button("View Wishlist", key="nav_wishlist"):
        st.session_state.page = "wishlist_page"

    st.sidebar.title("🛠️ User Panel")
    if st.sidebar.button("Admin Panel", key="nav_user_panel"):
        st.session_state.page = "user_panel"

    st.sidebar.title("🚪 Logout")
    if st.sidebar.button("Logout", key="nav_logout"):
        logout()

    # Dark mode toggle
    st.sidebar.checkbox("🌙 Dark Mode", value=st.session_state.dark_mode, key="dark_mode_toggle")
    if st.session_state.dark_mode_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = st.session_state.dark_mode_toggle
        st.rerun()

def footer():
    st.markdown("""
    <div class="footer">
        <div class="footer-column">
            <h4>Get to Know Us</h4>
            <ul>
                <li><a href="https://www.aboutrearcart.in/?utm_source=gateway&utm_medium=footer">About Rearcart</a></li>
                <li><a href="https://rearcart.jobs/">Careers</a></li>
                <li><a href="https://press.aboutrearcart.in/?utm_source=gateway&utm_medium=footer">Press Releases</a></li>
                <li><a href="https://www.rearcart.science/">Rearcart Science</a></li>
            </ul>
        </div>
        <div class="footer-column">
            <h4>Connect with Us</h4>
            <ul>
                <li><a href="https://www.rearcart.in/gp/redirect.html/ref=footer_fb?location=http://www.facebook.com/RearcartIN&token=2075D5EAC7BB214089728E2183FD391706D41E94&6">Facebook</a></li>
                <li><a href="https://www.rearcart.in/gp/redirect.html/ref=footer_twitter?location=http://twitter.com/RearcartIN&token=A309DFBFCB1E37A808FF531934855DC817F130B6&6">Twitter</a></li>
                <li><a href="https://www.rearcart.in/gp/redirect.html?location=https://www.instagram.com/rearcartdotin&token=264882C912E9D005CB1D9B61F12E125D5DF9BFC7&source=standards">Instagram</a></li>
            </ul>
        </div>
        <div class="footer-column">
            <h4>Make Money with Us</h4>
            <ul>
                <li><a href="https://www.rearcart.in/b/?node=2838698031&ld=AZINSOANavDesktopFooter_C&ref_=nav_footer_sell_C">Sell on Rearcart</a></li>
                <li><a href="https://accelerator.rearcart.in/?ref_=map_1_b2b_GW_FT">Sell under Rearcart Accelerator</a></li>
                <li><a href="https://brandservices.rearcart.in/?ref=AOINABRLGNRFOOT&ld=AOINABRLGNRFOOT">Protect and Build Your Brand</a></li>
                <li><a href="https://sell.rearcart.in/grow-your-business/rearcart-global-selling.html?ld=AZIN_Footer_V1&ref=AZIN_Footer_V1">Rearcart Global Selling</a></li>
                <li><a href="https://supply.rearcart.com/?ref_=footer_sta&lang=en-IN">Supply to Rearcart</a></li>
                <li><a href="https://affiliate-program.rearcart.in/?utm_campaign=assocshowcase&utm_medium=footer&utm_source=GW&ref_=footer_assoc">Become an Affiliate</a></li>
                <li><a href="https://services.rearcart.in/services/fulfilment-by-rearcart/benefits.html/ref=az_footer_fba?ld=AWRGINFBAfooter">Fulfilment by Rearcart</a></li>
                <li><a href="https://advertising.rearcart.in/?ref=Amz.in">Advertise Your Products</a></li>
                <li><a href="https://www.rearcartpay.in/merchant">Rearcart Pay on Merchants</a></li>
            </ul>
        </div>
        <div class="footer-column">
            <h4>Let Us Help You</h4>
            <ul>
                <li><a href="https://www.rearcart.in/gp/css/homepage.html?ref_=footer_ya">Your Account</a></li>
                <li><a href="https://www.rearcart.in/gp/css/returns/homepage.html?ref_=footer_hy_f_4">Returns Centre</a></li>
                <li><a href="https://www.rearcart.in/your-product-safety-alerts?ref_=footer_bsx_ypsa">Recalls and Product Safety Alerts</a></li>
                <li><a href="https://www.rearcart.in/gp/help/customer/display.html?nodeId=201083470&ref_=footer_swc">100% Purchase Protection</a></li>
                <li><a href="https://www.rearcart.in/gp/browse.html?node=6967393031&ref_=footer_mobapp">Rearcart App Download</a></li>
                <li><a href="https://www.rearcart.in/gp/help/customer/display.html?nodeId=200507590&ref_=footer_gw_m_b_he">Help</a></li>
            </ul>
        </div>
        <div class="social-icons">
            <a href="https://facebook.com/rearcart" target="_blank">📘</a>
            <a href="https://twitter.com/rearcart" target="_blank">🐦</a>
            <a href="https://instagram.com/rearcart" target="_blank">📸</a>
            <a href="https://whatsapp.com/channel/rearcart" target="_blank">💬</a>
            <a href="https://linkedin.com/company/rearcart" target="_blank">💼</a>
            <a href="https://youtube.com/rearcart" target="_blank">🎥</a>
            <a href="https://pinterest.com/rearcart" target="_blank">📌</a>
        </div>
        <div class="copyright">
            &copy; 2025 Rearcart. All rights reserved.
        </div>
    </div>
    """, unsafe_allow_html=True)
