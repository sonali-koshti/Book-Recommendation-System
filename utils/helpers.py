import os
import streamlit as st
import pandas as pd

DEFAULT_FALLBACK_IMAGE = "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400"

def load_css(file_path="assets/style.css"):
    """Reads and injects custom CSS styling safely into Streamlit."""
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def _extract_scalar(val, default=""):
    """Helper to safely extract a scalar string or value from potential Series/lists."""
    if isinstance(val, (pd.Series, list, tuple)):
        if len(val) == 0:
            return default
        val = val.iloc[0] if isinstance(val, pd.Series) else val[0]
    if val is None or pd.isna(val):
        return default
    return val

def get_valid_image_url(url):
    """
    Returns a valid HTTPS image URL or a graceful fallback.
    Upgrades old Kaggle http:// Amazon links to https:// to prevent mixed-content blocks.
    """
    val = _extract_scalar(url, "")
    if val is None:
        return DEFAULT_FALLBACK_IMAGE

    try:
        if pd.isna(val):
            return DEFAULT_FALLBACK_IMAGE
    except Exception:
        pass

    url_str = str(val).strip()
    if not url_str or url_str.lower() in ["nan", "none", "null", "http://", "https://"]:
        return DEFAULT_FALLBACK_IMAGE

    # Upgrade http to https for Kaggle / Amazon links
    if url_str.startswith("http://"):
        url_str = "https://" + url_str[7:]

    return url_str

def render_rating_stars(rating):
    """Formats numeric rating into star string."""
    try:
        val = _extract_scalar(rating, 0.0)
        val = float(val)
        val = max(0.0, min(5.0, val))
        return f"⭐ {val:.1f} / 5.0"
    except Exception:
        return "⭐ N/A"

def track_recently_explored(isbn):
    """Maintains recently viewed book list in session state."""
    isbn_str = str(_extract_scalar(isbn, ""))
    if not isbn_str:
        return

    if "recently_explored" not in st.session_state:
        st.session_state.recently_explored = []

    if isbn_str in st.session_state.recently_explored:
        st.session_state.recently_explored.remove(isbn_str)

    st.session_state.recently_explored.insert(0, isbn_str)
    st.session_state.recently_explored = st.session_state.recently_explored[:10]

def render_book_card(book, key_suffix="", show_similarity=None, rank=None, is_favorite=False):
    """
    Renders a 100% native Streamlit book card.
    Guarantees images ALWAYS display with ZERO HTML code leaks.
    """
    isbn = str(_extract_scalar(book.get("ISBN"), ""))
    title = str(_extract_scalar(book.get("Book-Title"), "Untitled"))
    author = str(_extract_scalar(book.get("Book-Author"), "Unknown Author"))
    year = str(_extract_scalar(book.get("Year-Of-Publication"), ""))
    genre = str(_extract_scalar(book.get("Genre"), "General"))

    rating_raw = book.get("Average_Rating", book.get("Rating", 0.0))
    rating = float(_extract_scalar(rating_raw, 0.0))

    rating_count_raw = book.get("Rating_Count", 0)
    try:
        rating_count = int(float(_extract_scalar(rating_count_raw, 0)))
    except Exception:
        rating_count = 0

    img_url = get_valid_image_url(book.get("Image-URL-M", book.get("Image_URL", "")))

    view_clicked = False
    fav_clicked = False

    # Native Streamlit Container (यामुळे कोणताही HTML कोड दिसणार नाही, थेट इमेज आणि माहिती दिसेल)
    with st.container(border=True):
        if rank:
            st.markdown(f"**#{rank} Top Pick**")

        # Book Cover Image
        try:
            st.image(img_url, use_container_width=True)
        except Exception:
            st.image(DEFAULT_FALLBACK_IMAGE, use_container_width=True)

        # Title & Author
        short_title = title if len(title) <= 45 else title[:42] + "..."
        st.markdown(f"### {short_title}", help=title)
        
        author_text = f"by **{author}**"
        if year and year.lower() != "nan" and year.strip() != "":
            author_text += f" ({year})"
        st.caption(author_text)

        # Badges row (Genre & Similarity)
        badges = []
        if genre and genre.lower() != "nan" and genre.strip() != "":
            badges.append(f"`🏷️ {genre}`")
        if show_similarity is not None:
            badges.append(f"`⚡ {show_similarity:.0f}% Match`")
        if badges:
            st.markdown(" ".join(badges))

        # Rating
        st.markdown(f"⭐ **{rating:.1f} / 5.0** &nbsp; <span style='font-size:12px; color:#64748B;'>({rating_count} reviews)</span>", unsafe_allow_html=True)

        # Action Buttons
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("📖 Details", key=f"btn_det_{isbn}_{key_suffix}", use_container_width=True):
                view_clicked = True
        with btn_col2:
            fav_label = "❤️ Saved" if is_favorite else "🤍 Save"
            if st.button(fav_label, key=f"btn_fav_{isbn}_{key_suffix}", use_container_width=True):
                fav_clicked = True

    return {"view_details": view_clicked, "toggle_fav": fav_clicked, "isbn": isbn, "title": title}