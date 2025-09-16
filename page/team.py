import streamlit as st
from utils import safe_image_path
from data import load_json

def render():
    team_members = load_json("team.json", [
        {"name": "Alice Walker", "role": "CEO", "image": "assets/team1.png", "bio": "Leading company vision and strategy."},
        {"name": "Bob Johnson", "role": "CTO", "image": "assets/team2.png", "bio": "In charge of all technical development."},
        {"name": "Carol Lee", "role": "Marketing Manager", "image": "assets/team3.png", "bio": "Driving marketing and customer engagement."},
    ])
    st.header("Meet the Team")
    cols = st.columns(len(team_members))
    for col, member in zip(cols, team_members):
        with col:
            img_path = safe_image_path(member.get("image", ""))
            st.image(img_path, use_container_width=True, caption=f"{member['name']} - {member['role']}")
            st.write(member["bio"])
    if st.button("Back to Products"):
        st.session_state.page = "products"
