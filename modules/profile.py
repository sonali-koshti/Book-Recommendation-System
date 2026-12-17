import streamlit as st
import pandas as pd
from utils.data_loader import load_favorites, load_user_ratings, get_complete_books_data
from modules.auth import get_users_df, save_users_df

def render_profile_page():
    """
    Renders a rich, professional User Profile with:
    - Account Info Card & Avatar
    - Activity Statistics (Favorites, Ratings, Explored)
    - Password Update Manager
    - Quick Favorites List
    """
    username = st.session_state.get("username", "User")
    role = st.session_state.get("role", "User")

    # Fetch email from users.csv if missing
    users_df = get_users_df()
    user_row = users_df[users_df["Username"].str.lower() == str(username).lower()]
    email = user_row.iloc[0].get("Email", "user@example.com") if not user_row.empty else st.session_state.get("email", "user@example.com")
    joined_date = user_row.iloc[0].get("Created_At", "2024-01-01") if not user_row.empty else "Recent"

    st.markdown('<div class="main-header-title" style="text-align:left;">👤 User Profile & Settings</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-header-subtitle" style="text-align:left;">Manage your account details, security credentials, and view your reading activity.</div>', unsafe_allow_html=True)

    # Activity Metrics
    favs = load_favorites()
    user_favs = favs[favs["Username"] == str(username)] if not favs.empty and "Username" in favs.columns else pd.DataFrame()
    user_favs_count = len(user_favs)

    user_ratings = load_user_ratings()
    ratings_count = len(user_ratings[user_ratings["Username"] == str(username)]) if not user_ratings.empty and "Username" in user_ratings.columns else 0
    explored_count = len(st.session_state.get("recently_explored", []))

    # Top 3 Stat Cards
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="stat-card"><div class="stat-label">❤️ Saved Favorites</div><div class="stat-value">{user_favs_count}</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-card"><div class="stat-label">⭐ Ratings Contributed</div><div class="stat-value">{ratings_count}</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-card"><div class="stat-label">🕒 Explored Books</div><div class="stat-value">{explored_count}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Two Main Columns: Profile Details vs Password Change
    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        with st.container(border=True):
            st.markdown(f"""
            <div style="display:flex; align-items:center; gap:16px; margin-bottom:16px;">
                <div style="width:64px; height:64px; border-radius:50%; background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%); display:flex; align-items:center; justify-content:center; font-size:30px; color:#FFFFFF; box-shadow: 0 4px 12px rgba(37,99,235,0.3);">
                    👤
                </div>
                <div>
                    <h2 style="margin:0; font-size:24px; color:#0F172A;">{username}</h2>
                    <span style="background:#EFF6FF; color:#2563EB; font-size:12px; font-weight:700; padding:3px 10px; border-radius:12px; border:1px solid #BFDBFE;">{role.upper()}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")
            st.markdown(f"**📧 Email Address:** `{email}`")
            st.markdown(f"**📅 Member Since:** `{joined_date}`")
            st.markdown(f"**🛡️ Account Status:** `Active & Verified ✅`")

            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🚪 Logout from this Device", type="secondary", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.username = ""
                st.session_state.role = ""
                st.session_state.email = ""
                st.session_state.current_page = "🏠 Dashboard"
                st.session_state.recently_explored = []
                st.rerun()

    with col_right:
        with st.container(border=True):
            st.markdown('<h3 style="margin-top:0; font-size:20px; color:#0F172A;">🔒 Update Password</h3>', unsafe_allow_html=True)
            st.caption("Keep your account secure by using a strong password.")

            with st.form("update_password_form", clear_on_submit=True):
                old_pass = st.text_input("Current Password", type="password", placeholder="Enter current password")
                new_pass = st.text_input("New Password (min 4 chars)", type="password", placeholder="Enter new password")
                confirm_new = st.text_input("Confirm New Password", type="password", placeholder="Re-enter new password")

                st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                pwd_submit = st.form_submit_button("💾 Save New Password", type="primary", use_container_width=True)

                if pwd_submit:
                    users_df = get_users_df()
                    user_match = users_df[users_df["Username"].str.lower() == str(username).lower()]

                    if user_match.empty:
                        st.error("❌ User account not found.")
                    elif user_match.iloc[0]["Password"] != old_pass.strip():
                        st.error("❌ Current password is incorrect.")
                    elif len(new_pass.strip()) < 4:
                        st.error("❌ New password must be at least 4 characters long.")
                    elif new_pass.strip() != confirm_new.strip():
                        st.error("❌ New passwords do not match.")
                    else:
                        idx = user_match.index[0]
                        users_df.loc[idx, "Password"] = new_pass.strip()
                        save_users_df(users_df)
                        st.success("🎉 Password updated successfully!")

    # Quick Reading List section below
    if not user_favs.empty:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">❤️ Your Saved Favorites Quick Peek</div>', unsafe_allow_html=True)
        books_df = get_complete_books_data()
        matched_fav_books = books_df[books_df["ISBN"].isin(user_favs["ISBN"].astype(str).tolist())].head(3)

        if not matched_fav_books.empty:
            cols = st.columns(3)
            for idx, (_, b) in enumerate(matched_fav_books.iterrows()):
                with cols[idx]:
                    with st.container(border=True):
                        st.markdown(f"**📖 {b['Book-Title']}**")
                        st.caption(f"by {b['Book-Author']}")
                        st.markdown(f"⭐ {b.get('Average_Rating', 0.0)} / 5.0")