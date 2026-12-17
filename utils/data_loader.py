import os
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

BOOKS_PATH = "dataset/Books.csv"
RATINGS_PATH = "dataset/Ratings.csv"
USER_RATINGS_PATH = "user_ratings.csv"
FAVORITES_PATH = "favorites.csv"
REGISTERED_USERS_PATH = "users.csv"

def read_csv_robust(filepath):
    if not os.path.exists(filepath): return pd.DataFrame()
    for enc in ["utf-8", "latin-1", "cp1252", "iso-8859-1"]:
        for sep in [None, ";", ","]:
            try:
                if sep is None:
                    df = pd.read_csv(filepath, encoding=enc, dtype=str, on_bad_lines="skip", engine="python")
                else:
                    df = pd.read_csv(filepath, sep=sep, encoding=enc, dtype=str, on_bad_lines="skip")
                if len(df.columns) > 1: return df
            except Exception: continue
    return pd.DataFrame()

def normalize_columns(df):
    if df.empty: return df
    rename_map = {}
    for col in df.columns:
        c = col.strip().lower().replace(" ", "-").replace("_", "-")
        if c in ["isbn", "id", "book_id"]: rename_map[col] = "ISBN"
        elif c in ["book-title", "title", "name", "original_title"]: rename_map[col] = "Book-Title"
        elif c in ["book-author", "author", "authors"]: rename_map[col] = "Book-Author"
        elif c in ["year-of-publication", "year", "pub-year", "publication_year"]: rename_map[col] = "Year-Of-Publication"
        elif c in ["publisher", "pub"]: rename_map[col] = "Publisher"
        elif c in ["image-url-m", "image-url", "image_url", "image-url-l"]: rename_map[col] = "Image-URL-M"
        elif c in ["image-url-s"]: rename_map[col] = "Image-URL-S"
        elif c in ["book-rating", "rating", "user-rating"]: rename_map[col] = "Book-Rating"
        elif c in ["user-id", "userid"]: rename_map[col] = "User-ID"
        elif c in ["genre", "category"]: rename_map[col] = "Genre"
        elif c in ["description", "summary"]: rename_map[col] = "Description"
    df = df.rename(columns=rename_map)
    return df.loc[:, ~df.columns.duplicated()]

@st.cache_data(show_spinner=False)
def load_ratings_raw():
    if not os.path.exists(RATINGS_PATH): return pd.DataFrame(columns=["User-ID", "ISBN", "Book-Rating"])
    df = read_csv_robust(RATINGS_PATH)
    if df.empty: return pd.DataFrame(columns=["User-ID", "ISBN", "Book-Rating"])
    df = normalize_columns(df)
    if "ISBN" in df.columns and "Book-Rating" in df.columns:
        df["Book-Rating"] = pd.to_numeric(df["Book-Rating"], errors="coerce").fillna(0)
        df["ISBN"] = df["ISBN"].astype(str).str.strip()
        df = df[df["Book-Rating"] > 0]
        return df.loc[:, ~df.columns.duplicated()]
    return pd.DataFrame(columns=["User-ID", "ISBN", "Book-Rating"])

@st.cache_data(show_spinner=False)
def load_books_raw():
    df = read_csv_robust(BOOKS_PATH)
    if df.empty: return pd.DataFrame()
    df = normalize_columns(df)
    for req in ["ISBN", "Book-Title", "Book-Author", "Year-Of-Publication", "Publisher", "Image-URL-M"]:
        if req not in df.columns: df[req] = "Unknown"
    if "Genre" not in df.columns: df["Genre"] = "Bestseller Fiction"
    if "Description" not in df.columns: df["Description"] = ""
    df = df.drop_duplicates(subset=["ISBN"]).reset_index(drop=True)

    # Ratings मधील संख्येनुसार प्रसिद्ध पुस्तकांना वर आणणे
    ratings_df = load_ratings_raw()
    if not ratings_df.empty:
        popularity_counts = ratings_df["ISBN"].value_counts().reset_index()
        popularity_counts.columns = ["ISBN", "Popularity_Rank_Count"]
        df = df.merge(popularity_counts, on="ISBN", how="left")
        df["Popularity_Rank_Count"] = df["Popularity_Rank_Count"].fillna(0)
        df = df.sort_values(by="Popularity_Rank_Count", ascending=False).reset_index(drop=True)
        df = df.drop(columns=["Popularity_Rank_Count"])

    if len(df) > 10000: df = df.head(10000)
    return df.loc[:, ~df.columns.duplicated()]

def load_user_ratings():
    if not os.path.exists(USER_RATINGS_PATH): return pd.DataFrame(columns=["Username", "ISBN", "Rating", "Timestamp"])
    try:
        df = pd.read_csv(USER_RATINGS_PATH, dtype=str)
        df["Rating"] = pd.to_numeric(df.get("Rating", 0), errors="coerce").fillna(0)
        return df.loc[:, ~df.columns.duplicated()]
    except Exception: return pd.DataFrame(columns=["Username", "ISBN", "Rating", "Timestamp"])

def get_complete_books_data():
    books = load_books_raw().copy()
    base_ratings = load_ratings_raw().copy()
    user_ratings = load_user_ratings().copy()
    if books.empty: return books

    ratings_list = []
    if not base_ratings.empty and "ISBN" in base_ratings.columns:
        base_clean = base_ratings[base_ratings["Book-Rating"] > 0][["ISBN", "Book-Rating"]].copy()
        if base_clean["Book-Rating"].max() > 5.0:
            base_clean["Book-Rating"] = (base_clean["Book-Rating"] / 2.0)
        base_clean = base_clean.rename(columns={"Book-Rating": "Rating"})
        ratings_list.append(base_clean)

    if not user_ratings.empty and "ISBN" in user_ratings.columns:
        user_clean = user_ratings[user_ratings["Rating"] > 0][["ISBN", "Rating"]].copy()
        ratings_list.append(user_clean)

    if "Average_Rating" in books.columns: books = books.drop(columns=["Average_Rating"])
    if "Rating_Count" in books.columns: books = books.drop(columns=["Rating_Count"])

    if ratings_list:
        combined = pd.concat(ratings_list, ignore_index=True)
        stats = combined.groupby("ISBN").agg(Average_Rating=("Rating", "mean"), Rating_Count=("Rating", "count")).reset_index()
        books = books.merge(stats, on="ISBN", how="left")
        books["Average_Rating"] = books["Average_Rating"].fillna(0.0).round(1)
        books["Rating_Count"] = books["Rating_Count"].fillna(0).astype(int)
    else:
        books["Average_Rating"] = 0.0
        books["Rating_Count"] = 0

    return books.loc[:, ~books.columns.duplicated()]

def load_favorites():
    if not os.path.exists(FAVORITES_PATH): return pd.DataFrame(columns=["Username", "ISBN", "Book-Title"])
    try: return pd.read_csv(FAVORITES_PATH, dtype=str)
    except Exception: return pd.DataFrame(columns=["Username", "ISBN", "Book-Title"])

def is_book_favorite(username, isbn):
    favs = load_favorites()
    return not favs.empty and ((favs["Username"] == str(username)) & (favs["ISBN"] == str(isbn))).any()

def add_user_favorite(username, isbn, book_title):
    favs = load_favorites()
    if not is_book_favorite(username, isbn):
        new_row = pd.DataFrame([{"Username": str(username), "ISBN": str(isbn), "Book-Title": str(book_title)}])
        favs = pd.concat([favs, new_row], ignore_index=True)
        favs.to_csv(FAVORITES_PATH, index=False)
        return True
    return False

def remove_user_favorite(username, isbn):
    favs = load_favorites()
    if not favs.empty:
        favs = favs[~((favs["Username"] == str(username)) & (favs["ISBN"] == str(isbn)))]
        favs.to_csv(FAVORITES_PATH, index=False)
        return True
    return False

def get_user_rating_for_book(username, isbn):
    ratings = load_user_ratings()
    if ratings.empty: return None
    match = ratings[(ratings["Username"] == str(username)) & (ratings["ISBN"] == str(isbn))]
    return float(match.iloc[0]["Rating"]) if not match.empty else None

def submit_user_rating(username, isbn, rating_val):
    ratings = load_user_ratings()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    mask = (ratings["Username"] == str(username)) & (ratings["ISBN"] == str(isbn))
    if mask.any():
        ratings.loc[mask, "Rating"] = rating_val
        ratings.loc[mask, "Timestamp"] = timestamp
    else:
        ratings = pd.concat([ratings, pd.DataFrame([{"Username": str(username), "ISBN": str(isbn), "Rating": rating_val, "Timestamp": timestamp}])], ignore_index=True)
    ratings.to_csv(USER_RATINGS_PATH, index=False)
    load_books_raw.clear()
    load_ratings_raw.clear()
    return True

def add_new_book(book_dict):
    df = load_books_raw()
    df = pd.concat([df, pd.DataFrame([book_dict])], ignore_index=True)
    df.to_csv(BOOKS_PATH, index=False)
    load_books_raw.clear()
    return True