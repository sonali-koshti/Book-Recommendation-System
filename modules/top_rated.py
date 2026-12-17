import streamlit as st
import pandas as pd
from utils.helpers import render_book_card, track_recently_explored
from utils.data_loader import get_complete_books_data, add_user_favorite, remove_user_favorite, is_book_favorite

def render_top_rated_page():
    st.markdown('<div class="main-header-title" style="text-align:left; font-size: 24px; font-weight: bold; margin-bottom: 10px;">⭐ Top Rated Books</div>', unsafe_allow_html=True)
    username = st.session_state.get("username", "User")
    books_df = get_complete_books_data()

    if books_df is None or books_df.empty:
        st.warning("No books data found.")
        return

    # Column name mapping (जर Rating_Count किंवा Rating-Count वेगळे असेल तर सुरक्षित ठेवण्यासाठी)
    rating_col = "Average_Rating" if "Average_Rating" in books_df.columns else "rating"
    votes_col = "Rating_Count" if "Rating_Count" in books_df.columns else "ratings_count"
    
    min_votes = st.slider("Minimum Review Count Threshold:", 1, 50, 2)
    
    # Filter and sort
    ranked = books_df[books_df[votes_col] >= min_votes].sort_values(
        by=[rating_col, votes_col], 
        ascending=[False, False]
    ).reset_index(drop=True)

    # Performance साठी top 60 पुस्तके दाखवा
    display_ranked = ranked.head(60)

    cols = st.columns(3)
    for idx, (_, book) in enumerate(display_ranked.iterrows()):
        with cols[idx % 3]:
            isbn_val = str(book.get("ISBN", ""))
            book_title = str(book.get("Book-Title", book.get("title", "")))
            
            is_fav = is_book_favorite(username, isbn_val)
            action = render_book_card(book, key_suffix=f"top_{idx}", rank=idx+1, is_favorite=is_fav)
            
            if action.get("view_details"):
                st.session_state.selected_book_isbn = isbn_val
                try:
                    track_recently_explored(isbn_val)
                except Exception:
                    pass
                st.session_state.current_page = "📖 Book Details"
                st.rerun()
                
            if action.get("toggle_fav"):
                if is_fav:
                    remove_user_favorite(username, isbn_val)
                else:
                    add_user_favorite(username, isbn_val, book_title)
                st.rerun()