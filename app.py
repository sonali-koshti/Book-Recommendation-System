import streamlit as st
from utils.helpers import load_css
from utils.data_loader import get_complete_books_data
from modules.auth import render_auth_page
from modules.dashboard import render_dashboard
from modules.search_books import render_search_page
from modules.book_details import render_book_details
from modules.top_rated import render_top_rated_page
from modules.recommendation import render_recommendations_page
from modules.favorites import render_favorites_page
from modules.profile import render_profile_page
from modules.admin import render_admin_page

st.set_page_config(
    page_title="Book Recommendation System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css("assets/style.css")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "role" not in st.session_state:
    st.session_state.role = "User"
if "current_page" not in st.session_state:
    st.session_state.current_page = "🏠 Dashboard"
if "recently_explored" not in st.session_state:
    st.session_state.recently_explored = []
if "selected_book_isbn" not in st.session_state:
    st.session_state.selected_book_isbn = None

def main():
    if not st.session_state.logged_in:
        render_auth_page()
        return

    username = st.session_state.get("username", "User")
    user_role = st.session_state.get("role", "User")

    with st.sidebar:
        st.markdown(f"""
        <div style="text-align:center; padding: 10px 0 15px 0;">
            <div style="font-size: 32px;">📚</div>
            <div style="font-size: 17px; font-weight: 800; color: #FFFFFF;">Book Recommendation</div>
            <div style="font-size: 12px; color: #94A3B8;">Welcome, <strong style="color:#60A5FA;">{username}</strong></div>
            <div style="display:inline-block; background-color: rgba(59, 130, 246, 0.2); color: #93C5FD; font-size:10px; font-weight:700; padding:2px 8px; border-radius:12px; margin-top:4px;">{user_role.upper()}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")

        nav_options = [
            "🏠 Dashboard",
            "🔍 Search Books",
            "📖 Book Details",
            "⭐ Top Rated Books",
            "🤖 Book Recommendation",
            "❤️ My Favorites",
            "👤 My Profile"
        ]

        if user_role == "Admin":
            nav_options.append("👨💼 Admin Panel")

        if st.session_state.current_page not in nav_options:
            st.session_state.current_page = nav_options[0]

        selected_page = st.radio(
            "Menu",
            nav_options,
            index=nav_options.index(st.session_state.current_page),
            label_visibility="collapsed"
        )

        if selected_page != st.session_state.current_page:
            st.session_state.current_page = selected_page
            st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = "User"
            st.session_state.current_page = "🏠 Dashboard"
            st.session_state.recently_explored = []
            st.session_state.selected_book_isbn = None
            st.rerun()

    active_page = st.session_state.current_page
    if active_page == "🏠 Dashboard":
        render_dashboard()
    elif active_page == "🔍 Search Books":
        render_search_page()
    elif active_page == "📖 Book Details":
        render_book_details()
    elif active_page == "⭐ Top Rated Books":
        render_top_rated_page()
    elif active_page == "🤖 Book Recommendation":
        render_recommendations_page()
    elif active_page == "❤️ My Favorites":
        render_favorites_page()
    elif active_page == "👤 My Profile":
        render_profile_page()
    elif active_page == "👨💼 Admin Panel":
        render_admin_page()
    else:
        render_dashboard()

if __name__ == "__main__":
    main()