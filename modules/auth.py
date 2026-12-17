import os
import re
import streamlit as st
import pandas as pd
from datetime import datetime

USERS_CSV = "users.csv"

def get_users_df():
    """Reads users.csv or creates a default one if absent."""
    if not os.path.exists(USERS_CSV):
        df = pd.DataFrame([
            {"Username": "admin", "Email": "admin@bookrec.com", "Password": "admin123", "Role": "Admin", "Created_At": "2024-01-01 10:00:00"},
            {"Username": "demo_user", "Email": "user@bookrec.com", "Password": "user123", "Role": "User", "Created_At": "2024-01-01 10:00:00"}
        ])
        df.to_csv(USERS_CSV, index=False)
        return df
    try:
        return pd.read_csv(USERS_CSV, dtype=str)
    except Exception:
        return pd.DataFrame(columns=["Username", "Email", "Password", "Role", "Created_At"])

def save_users_df(df):
    """Safely saves users dataframe to CSV."""
    df.to_csv(USERS_CSV, index=False)

def is_valid_email(email):
    """Simple email syntax verification."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return bool(re.match(pattern, email.strip()))

def render_auth_page():
    """
    Renders login screen where:
    - BOTH 'Sign In' and 'Create Account' text are 100% PURE BRIGHT WHITE at all times (clicked or unclicked)
    - Underline is COMPLETELY removed (display: none)
    """
    auth_css = """
    <style>
    /* Full Page HD Books Background */
    .stApp {
        background-image: linear-gradient(rgba(11, 17, 32, 0.72), rgba(11, 17, 32, 0.72)),
                          url("https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=1600&auto=format&fit=crop&q=80") !important;
        background-size: cover !important;
        background-position: center center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
    }
    
    [data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Main Branding */
    .auth-title {
        font-size: 40px;
        font-weight: 800;
        text-align: center;
        color: #FFFFFF !important;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.7);
        margin-bottom: 2px;
        letter-spacing: -0.5px;
    }

    .auth-subtitle {
        text-align: center;
        color: #93C5FD !important;
        font-size: 16px;
        font-weight: 600;
        margin-bottom: 24px;
        text-shadow: 0 1px 6px rgba(0, 0, 0, 0.5);
    }

    /* =========================================================
       1. UNDERLINE पूर्णपणे नष्ट करणे (100% REMOVE RED/WHITE LINE)
       ========================================================= */
    [data-baseweb="tab-highlight"],
    [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-list"] hr,
    .stTabs hr {
        display: none !important;
        height: 0px !important;
        border: none !important;
        background: transparent !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 24px !important;
        margin-bottom: 12px !important;
        border-bottom: none !important;
        border: none !important;
        background: transparent !important;
    }

    /* =========================================================
       2. दोन्ही टॅब्स (Sign In व Create Account) नेहमी १००% PURE WHITE असणे
          (क्लिक केलेले असो किंवा नसो - BOTH ALWAYS BRIGHT WHITE)
       ========================================================= */
    .stTabs button[data-baseweb="tab"],
    .stTabs button[data-baseweb="tab"] *,
    .stTabs [data-baseweb="tab-list"] button,
    .stTabs [data-baseweb="tab-list"] button *,
    .stTabs [aria-selected="false"],
    .stTabs [aria-selected="false"] *,
    .stTabs [aria-selected="true"],
    .stTabs [aria-selected="true"] * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
        font-size: 19px !important;
        font-weight: 800 !important;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.9) !important;
        border: none !important;
        background: transparent !important;
        box-shadow: none !important;
    }

    /* Active Tab ला हलका सुंदर ग्लो */
    .stTabs [aria-selected="true"] * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-shadow: 0 0 12px rgba(255, 255, 255, 0.8), 0 2px 8px rgba(0,0,0,0.9) !important;
    }

    /* =========================================================
       MAIN FORM CARD
       ========================================================= */
    [data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.88) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 18px !important;
        padding: 28px 30px !important;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5) !important;
    }

    /* Form Labels & Headings */
    [data-testid="stForm"] label, 
    [data-testid="stForm"] p, 
    [data-testid="stForm"] span,
    [data-testid="stForm"] h3 {
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 15px !important;
    }

    /* Inputs */
    [data-testid="stForm"] input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        padding: 10px 12px !important;
    }

    [data-testid="stForm"] button[kind="primary"] {
        font-size: 16px !important;
        font-weight: 700 !important;
        padding: 12px 20px !important;
        border-radius: 10px !important;
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%) !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.4) !important;
        margin-top: 10px !important;
    }
    </style>
    """
    st.markdown(auth_css, unsafe_allow_html=True)

    # Header
    st.markdown('<div class="auth-title">📚 Book Recommendation System</div>', unsafe_allow_html=True)
    st.markdown('<div class="auth-subtitle">Discover • Explore • Recommend</div>', unsafe_allow_html=True)

    _, col2, _ = st.columns([1, 1.8, 1])

    with col2:
        tab_login, tab_register = st.tabs(["🔐 Sign In", "📝 Create Account"])

        # =====================================================
        # LOGIN TAB
        # =====================================================
        with tab_login:
            with st.form("login_form", clear_on_submit=False):
                st.markdown('<h3 style="color:#FFFFFF; margin-top:0px; margin-bottom:16px;">Welcome Back 👋</h3>', unsafe_allow_html=True)
                username_input = st.text_input("Username", placeholder="Enter your username")
                password_input = st.text_input("Password", type="password", placeholder="Enter your password")
                
                st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                login_btn = st.form_submit_button("🚀 Sign In to Account", type="primary", use_container_width=True)

                if login_btn:
                    username_clean = username_input.strip()
                    password_clean = password_input.strip()

                    if not username_clean or not password_clean:
                        st.warning("⚠️ Please fill in both username and password.")
                    else:
                        users_df = get_users_df()
                        matched_user = users_df[
                            (users_df["Username"].str.lower() == username_clean.lower()) &
                            (users_df["Password"] == password_clean)
                        ]

                        if not matched_user.empty:
                            user_row = matched_user.iloc[0]
                            st.session_state.logged_in = True
                            st.session_state.username = str(user_row["Username"])
                            st.session_state.email = str(user_row.get("Email", ""))
                            st.session_state.role = str(user_row.get("Role", "User"))
                            st.session_state.current_page = "🏠 Dashboard"
                            st.session_state.recently_explored = []
                            st.success("✅ Login successful! Redirecting...")
                            st.rerun()
                        else:
                            st.error("❌ Invalid Username or Password. Please try again.")

        # =====================================================
        # REGISTER TAB
        # =====================================================
        with tab_register:
            with st.form("register_form", clear_on_submit=False):
                st.markdown('<h3 style="color:#FFFFFF; margin-top:0px; margin-bottom:16px;">Create an Account 📖</h3>', unsafe_allow_html=True)
                reg_username = st.text_input("Username", placeholder="Choose a unique username")
                reg_email = st.text_input("Email", placeholder="Enter your email address")
                reg_password = st.text_input("Password", type="password", placeholder="Create a password (min 4 chars)")
                reg_confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")

                st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
                reg_btn = st.form_submit_button("✨ Create Account", type="primary", use_container_width=True)

                if reg_btn:
                    u_clean = reg_username.strip()
                    e_clean = reg_email.strip()
                    p_clean = reg_password.strip()
                    c_clean = reg_confirm.strip()

                    users_df = get_users_df()

                    if not u_clean or not e_clean or not p_clean or not c_clean:
                        st.warning("⚠️ Please fill in all fields.")
                    elif not is_valid_email(e_clean):
                        st.error("❌ Please provide a valid email address.")
                    elif len(p_clean) < 4:
                        st.error("❌ Password must be at least 4 characters long.")
                    elif p_clean != c_clean:
                        st.error("❌ Passwords do not match.")
                    elif not users_df.empty and u_clean.lower() in users_df["Username"].str.lower().values:
                        st.error("❌ Username already taken. Please choose another.")
                    else:
                        new_user = pd.DataFrame([{
                            "Username": u_clean,
                            "Email": e_clean,
                            "Password": p_clean,
                            "Role": "User",
                            "Created_At": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }])
                        users_df = pd.concat([users_df, new_user], ignore_index=True)
                        save_users_df(users_df)
                        st.success("🎉 Account created successfully! Please switch to Sign In.")