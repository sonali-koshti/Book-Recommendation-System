import streamlit as st
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from utils.data_loader import load_favorites

def create_feature_corpus(df):
    genre = df["Genre"].fillna("").astype(str) if "Genre" in df.columns else ""
    author = df["Book-Author"].fillna("").astype(str) if "Book-Author" in df.columns else ""
    publisher = df["Publisher"].fillna("").astype(str) if "Publisher" in df.columns else ""
    title = df["Book-Title"].fillna("").astype(str) if "Book-Title" in df.columns else ""
    desc = df["Description"].fillna("").astype(str) if "Description" in df.columns else ""
    return (title + " " + author + " " + author + " " + genre + " " + publisher + " " + desc).str.lower()

@st.cache_resource(show_spinner=False)
def get_tfidf_artifacts(corpus_tuple):
    tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    matrix = tfidf.fit_transform(list(corpus_tuple))
    return tfidf, matrix

def get_content_recommendations(df, selected_identifier, top_n=5):
    if df.empty: return pd.DataFrame()
    df_clean = df.copy().reset_index(drop=True)
    corpus = create_feature_corpus(df_clean)
    _, tfidf_matrix = get_tfidf_artifacts(tuple(corpus))
    
    sel = str(selected_identifier).strip().lower()
    matches = df_clean[(df_clean["ISBN"].str.lower() == sel) | (df_clean["Book-Title"].str.lower() == sel)]
    if matches.empty: return pd.DataFrame()
    
    idx = matches.index[0]
    sim_scores = cosine_similarity(tfidf_matrix[idx], tfidf_matrix).flatten()
    ranked = np.argsort(sim_scores)[::-1]
    
    recs = []
    for i in ranked:
        if i != idx:
            row = df_clean.iloc[i].to_dict()
            row["Similarity_Score"] = round(float(sim_scores[i]) * 100, 1)
            recs.append(row)
        if len(recs) >= top_n: break
    return pd.DataFrame(recs)

def get_recommendations_by_query(df, query_text, top_n=5):
    if df.empty or not query_text or not str(query_text).strip(): return pd.DataFrame()
    df_clean = df.copy().reset_index(drop=True)
    corpus = create_feature_corpus(df_clean)
    tfidf, tfidf_matrix = get_tfidf_artifacts(tuple(corpus))
    query_vec = tfidf.transform([str(query_text).lower()])
    sim_scores = cosine_similarity(query_vec, tfidf_matrix).flatten()
    ranked = np.argsort(sim_scores)[::-1]
    recs = []
    for i in ranked:
        if sim_scores[i] > 0.01:
            row = df_clean.iloc[i].to_dict()
            row["Similarity_Score"] = round(float(sim_scores[i]) * 100, 1)
            recs.append(row)
        if len(recs) >= top_n: break
    return pd.DataFrame(recs)

def get_user_personalized_recommendations(df, username, top_n=6):
    if df.empty: return pd.DataFrame()
    favs = load_favorites()
    user_favs = favs[favs["Username"] == str(username)] if not favs.empty else pd.DataFrame()
    df_clean = df.copy().reset_index(drop=True)
    
    if user_favs.empty:
        scored_df = df_clean.copy()
        if "Rating_Count" in scored_df.columns and "Average_Rating" in scored_df.columns:
            scored_df["Popularity_Weight"] = scored_df["Average_Rating"] * np.log1p(scored_df["Rating_Count"])
            return scored_df.sort_values(by="Popularity_Weight", ascending=False).head(top_n)
        return df_clean.head(top_n)
        
    favorite_isbns = set(user_favs["ISBN"].astype(str).tolist())
    fav_indices = df_clean[df_clean["ISBN"].isin(favorite_isbns)].index.tolist()
    if not fav_indices:
        return df_clean.sort_values(by=["Rating_Count", "Average_Rating"], ascending=[False, False]).head(top_n)
        
    corpus = create_feature_corpus(df_clean)
    _, tfidf_matrix = get_tfidf_artifacts(tuple(corpus))
    user_vec = np.asarray(tfidf_matrix[fav_indices].mean(axis=0))
    sim_scores = cosine_similarity(user_vec, tfidf_matrix).flatten()
    ranked = np.argsort(sim_scores)[::-1]
    recs = []
    for i in ranked:
        if i not in fav_indices:
            row = df_clean.iloc[i].to_dict()
            row["Similarity_Score"] = round(float(sim_scores[i]) * 100, 1)
            recs.append(row)
        if len(recs) >= top_n: break
    return pd.DataFrame(recs)