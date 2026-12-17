import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import get_complete_books_data, load_favorites, load_user_ratings, load_ratings_raw, add_new_book
from modules.auth import get_users_df

def render_admin_page():
    st.markdown('<div class="main-header-title" style="text-align:left;">👨💼 Administrator Panel</div>', unsafe_allow_html=True)
    if st.session_state.get("role") != "Admin":
        st.error("Access Restricted. Admins only.")
        return

    books_df = get_complete_books_data()
    users_df = get_users_df()
    user_ratings = load_user_ratings()

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Total Books", len(books_df))
    with c2: st.metric("Total Users", len(users_df))
    with c3: st.metric("Total Ratings", len(user_ratings) + len(load_ratings_raw()))

    st.markdown("---")
    st.markdown("### ➕ Add New Book")
    with st.form("add_book"):
        isbn = st.text_input("ISBN")
        title = st.text_input("Title")
        author = st.text_input("Author")
        year = st.text_input("Year", "2024")
        pub = st.text_input("Publisher", "Unknown")
        img = st.text_input("Cover Image URL", "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400")
        if st.form_submit_button("Add Book"):
            if isbn and title and author:
                add_new_book({"ISBN": isbn, "Book-Title": title, "Book-Author": author, "Year-Of-Publication": year, "Publisher": pub, "Image-URL-M": img})
                st.success("Book added!")
                st.rerun()