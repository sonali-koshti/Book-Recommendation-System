import streamlit as st
import pandas as pd
from utils.helpers import render_book_card, track_recently_explored
from utils.data_loader import get_complete_books_data, load_favorites, remove_user_favorite

def render_favorites_page():
    st.markdown('<div class="main-header-title" style="text-align:left;">❤️ My Reading List & Favorites</div>', unsafe_allow_html=True)
    username = st.session_state.get("username", "User")
    books_df = get_complete_books_data()
    favs_df = load_favorites()

    user_favs = favs_df[favs_df["Username"] == str(username)] if not favs_df.empty else pd.DataFrame()
    if user_favs.empty:
        st.info("Your reading list is empty. Click '❤️ Save' on any book to add it here.")
        return

    saved = books_df[books_df["ISBN"].isin(user_favs["ISBN"].astype(str).tolist())]
    cols = st.columns(3)
    for idx, (_, book) in enumerate(saved.iterrows()):
        with cols[idx % 3]:
            action = render_book_card(book, key_suffix=f"fav_{idx}", is_favorite=True)
            if action["view_details"]:
                st.session_state.selected_book_isbn = str(book["ISBN"])
                track_recently_explored(str(book["ISBN"]))
                st.session_state.current_page = "📖 Book Details"
                st.rerun()
            if action["toggle_fav"]:
                remove_user_favorite(username, book["ISBN"])
                st.rerun()