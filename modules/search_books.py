import streamlit as st
import pandas as pd
from utils.helpers import render_book_card, track_recently_explored
from utils.data_loader import get_complete_books_data, add_user_favorite, remove_user_favorite, is_book_favorite

def render_search_page():
    st.markdown('<div class="main-header-title" style="text-align:left;">🔍 Search & Explore Catalog</div>', unsafe_allow_html=True)
    username = st.session_state.get("username", "User")
    books_df = get_complete_books_data()

    if books_df.empty:
        st.warning("⚠️ No books dataset found.")
        return

    c1, c2 = st.columns([3, 1])
    with c1:
        search_query = st.text_input("Search by Title, Author, Publisher, or ISBN:", "")
    with c2:
        min_rating = st.slider("Min Rating:", 0.0, 5.0, 0.0, step=0.5)

    filtered = books_df.copy()
    if search_query.strip():
        q = search_query.strip().lower()
        filtered = filtered[
            filtered["Book-Title"].astype(str).str.lower().str.contains(q, na=False) |
            filtered["Book-Author"].astype(str).str.lower().str.contains(q, na=False) |
            filtered["Publisher"].astype(str).str.lower().str.contains(q, na=False) |
            filtered["ISBN"].astype(str).str.lower().str.contains(q, na=False)
        ]
    if min_rating > 0.0:
        filtered = filtered[filtered["Average_Rating"] >= min_rating]

    st.write(f"Showing **{len(filtered)}** result(s):")
    cols = st.columns(3)
    for idx, (_, book) in enumerate(filtered.iterrows()):
        with cols[idx % 3]:
            is_fav = is_book_favorite(username, book["ISBN"])
            action = render_book_card(book, key_suffix=f"search_{idx}", is_favorite=is_fav)
            if action["view_details"]:
                st.session_state.selected_book_isbn = str(book["ISBN"])
                track_recently_explored(str(book["ISBN"]))
                st.session_state.current_page = "📖 Book Details"
                st.rerun()
            if action["toggle_fav"]:
                if is_fav: remove_user_favorite(username, book["ISBN"])
                else: add_user_favorite(username, book["ISBN"], book["Book-Title"])
                st.rerun()