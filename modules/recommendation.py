import streamlit as st
import pandas as pd
from utils.helpers import render_book_card, track_recently_explored
from utils.data_loader import get_complete_books_data, add_user_favorite, remove_user_favorite, is_book_favorite, load_favorites
from utils.recommender import get_content_recommendations, get_recommendations_by_query, get_user_personalized_recommendations

def render_recommendations_page():
    st.markdown('<div class="main-header-title" style="text-align:left;">🤖 AI Recommendation Engine</div>', unsafe_allow_html=True)
    username = st.session_state.get("username", "User")
    books_df = get_complete_books_data()
    if books_df.empty: return

    t1, t2 = st.tabs(["🎯 Book-to-Book Similarity", "🔮 Personalized Feed"])
    with t1:
        picked = st.selectbox("Select a Base Book:", books_df["Book-Title"].tolist())
        k = st.slider("Count:", 2, 6, 3)
        if st.button("🚀 Recommend Similar Books", type="primary"):
            recs = get_content_recommendations(books_df, picked, top_n=k)
            if not recs.empty:
                cols = st.columns(len(recs))
                for idx, (_, b) in enumerate(recs.iterrows()):
                    with cols[idx]:
                        is_f = is_book_favorite(username, b["ISBN"])
                        sim = b.get("Similarity_Score", None)
                        action = render_book_card(b, key_suffix=f"b2b_{idx}", show_similarity=sim, is_favorite=is_f)
                        if action["view_details"]:
                            st.session_state.selected_book_isbn = str(b["ISBN"])
                            st.session_state.current_page = "📖 Book Details"
                            st.rerun()
                        if action["toggle_fav"]:
                            if is_f: remove_user_favorite(username, b["ISBN"])
                            else: add_user_favorite(username, b["ISBN"], b["Book-Title"])
                            st.rerun()

    with t2:
        pers = get_user_personalized_recommendations(books_df, username, top_n=6)
        cols = st.columns(3)
        for idx, (_, b) in enumerate(pers.iterrows()):
            with cols[idx % 3]:
                is_f = is_book_favorite(username, b["ISBN"])
                sim = b.get("Similarity_Score", None)
                action = render_book_card(b, key_suffix=f"pers_{idx}", show_similarity=sim, is_favorite=is_f)
                if action["view_details"]:
                    st.session_state.selected_book_isbn = str(b["ISBN"])
                    st.session_state.current_page = "📖 Book Details"
                    st.rerun()
                if action["toggle_fav"]:
                    if is_f: remove_user_favorite(username, b["ISBN"])
                    else: add_user_favorite(username, b["ISBN"], b["Book-Title"])
                    st.rerun()