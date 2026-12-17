import streamlit as st
import pandas as pd
from utils.helpers import render_book_card, track_recently_explored
from utils.data_loader import get_complete_books_data, add_user_favorite, remove_user_favorite, is_book_favorite
from utils.recommender import get_user_personalized_recommendations
from modules.auth import get_users_df

def render_dashboard():
    username = st.session_state.get("username", "User")
    st.markdown(f'<div class="main-header-title" style="text-align:left;">Welcome, {username} 👋</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-header-subtitle" style="text-align:left;">Discover your next favorite read, explore top ratings, and manage your collection.</div>', unsafe_allow_html=True)

    books_df = get_complete_books_data()
    users_df = get_users_df()

    total_books = len(books_df)
    total_users = len(users_df)
    avg_system_rating = round(books_df["Average_Rating"][books_df["Average_Rating"] > 0].mean(), 1) if not books_df.empty else 0.0
    top_books_count = len(books_df[books_df["Average_Rating"] >= 3.5])

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="stat-card"><div class="stat-label">📚 Total Books</div><div class="stat-value">{total_books:,}</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="stat-card"><div class="stat-label">👥 Total Users</div><div class="stat-value">{total_users:,}</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="stat-card"><div class="stat-label">⭐ Average Rating</div><div class="stat-value">{avg_system_rating:.1f} / 5.0</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="stat-card"><div class="stat-label">🔥 Highly Rated</div><div class="stat-value">{top_books_count:,}</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🤖 Recommended For You</div>', unsafe_allow_html=True)
    rec_books = get_user_personalized_recommendations(books_df, username, top_n=3)
    
    if not rec_books.empty:
        cols = st.columns(3)
        for idx, (_, book) in enumerate(rec_books.iterrows()):
            with cols[idx % 3]:
                is_fav = is_book_favorite(username, book["ISBN"])
                sim = book.get("Similarity_Score", None)
                action = render_book_card(book, key_suffix=f"dash_rec_{idx}", show_similarity=sim, is_favorite=is_fav)
                if action["view_details"]:
                    st.session_state.selected_book_isbn = str(book["ISBN"])
                    track_recently_explored(str(book["ISBN"]))
                    st.session_state.current_page = "📖 Book Details"
                    st.rerun()
                if action["toggle_fav"]:
                    if is_fav: remove_user_favorite(username, book["ISBN"])
                    else: add_user_favorite(username, book["ISBN"], book["Book-Title"])
                    st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔥 Most Popular Bestsellers</div>', unsafe_allow_html=True)
    popular = books_df.sort_values(by=["Rating_Count", "Average_Rating"], ascending=[False, False]).head(6)
    cols_pop = st.columns(3)
    for idx, (_, book) in enumerate(popular.iterrows()):
        with cols_pop[idx % 3]:
            is_fav = is_book_favorite(username, book["ISBN"])
            action = render_book_card(book, key_suffix=f"dash_pop_{idx}", is_favorite=is_fav)
            if action["view_details"]:
                st.session_state.selected_book_isbn = str(book["ISBN"])
                track_recently_explored(str(book["ISBN"]))
                st.session_state.current_page = "📖 Book Details"
                st.rerun()
            if action["toggle_fav"]:
                if is_fav: remove_user_favorite(username, book["ISBN"])
                else: add_user_favorite(username, book["ISBN"], book["Book-Title"])
                st.rerun()