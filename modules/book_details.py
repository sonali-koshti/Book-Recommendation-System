import streamlit as st
import pandas as pd
from utils.helpers import get_valid_image_url, render_book_card, track_recently_explored
from utils.data_loader import (
    get_complete_books_data,
    add_user_favorite,
    remove_user_favorite,
    is_book_favorite,
    get_user_rating_for_book,
    submit_user_rating
)
from utils.recommender import get_content_recommendations

def render_book_details():
    username = st.session_state.get("username", "User")
    books_df = get_complete_books_data()

    if books_df.empty:
        st.warning("⚠️ No books available.")
        return

    selected_isbn = st.session_state.get("selected_book_isbn", None)
    all_titles = books_df["Book-Title"].tolist()
    all_isbns = books_df["ISBN"].tolist()
    
    default_index = 0
    if selected_isbn and selected_isbn in all_isbns:
        default_index = all_isbns.index(selected_isbn)

    picked_title = st.selectbox("📖 Select Book:", all_titles, index=default_index)
    matched = books_df[books_df["Book-Title"] == picked_title]
    if matched.empty: return

    book = matched.iloc[0]
    isbn = str(book["ISBN"])
    st.session_state.selected_book_isbn = isbn
    track_recently_explored(isbn)

    col1, col2 = st.columns([1, 2], gap="large")
    with col1:
        st.image(get_valid_image_url(book.get("Image-URL-M")), use_container_width=True)
        is_fav = is_book_favorite(username, isbn)
        if st.button("💔 Remove Favorite" if is_fav else "❤️ Add to Favorites", use_container_width=True):
            if is_fav: remove_user_favorite(username, isbn)
            else: add_user_favorite(username, isbn, str(book["Book-Title"]))
            st.rerun()

    with col2:
        st.markdown(f"## {book['Book-Title']}")
        st.markdown(f"**Author:** {book['Book-Author']} | **Year:** {book.get('Year-Of-Publication', 'N/A')}")
        st.markdown(f"**Publisher:** {book.get('Publisher', 'Unknown')} | **ISBN:** `{isbn}`")
        st.markdown(f"⭐ **{book.get('Average_Rating', 0.0)} / 5.0** ({book.get('Rating_Count', 0)} ratings)")
        
        st.markdown("---")
        st.markdown("### ⭐ Rate this Book")
        curr_r = get_user_rating_for_book(username, isbn)
        r_choice = st.select_slider("Your Rating:", options=[1, 2, 3, 4, 5], value=int(curr_r) if curr_r else 5)
        if st.button("Submit Rating", type="primary"):
            submit_user_rating(username, isbn, r_choice)
            st.success(f"Rated {r_choice} stars!")
            st.rerun()

    st.markdown("---")
    st.markdown("### 🤖 Similar Books")
    similar = get_content_recommendations(books_df, isbn, top_n=3)
    if not similar.empty:
        cols = st.columns(3)
        for idx, (_, s_book) in enumerate(similar.iterrows()):
            with cols[idx % 3]:
                is_f = is_book_favorite(username, s_book["ISBN"])
                sim = s_book.get("Similarity_Score", None)
                action = render_book_card(s_book, key_suffix=f"sim_{idx}", show_similarity=sim, is_favorite=is_f)
                if action["view_details"]:
                    st.session_state.selected_book_isbn = str(s_book["ISBN"])
                    st.rerun()
                if action["toggle_fav"]:
                    if is_f: remove_user_favorite(username, s_book["ISBN"])
                    else: add_user_favorite(username, s_book["ISBN"], s_book["Book-Title"])
                    st.rerun()