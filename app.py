import streamlit as st
import playfair_module
import rsa_module

# =========================
#  PASTEL SOLID THEME (NO GRADIENT)
# =========================
def apply_pastel_theme(mode: str):
    # mode: "playfair" (xanh pastel) hoặc "rsa" (tím pastel)
    if mode == "playfair":
        app_bg = "#EAF7F1"      # mint very light
        sidebar_bg = "#DDF2EA"  # mint light
        card_bg = "#FFFFFF"
        text = "#0F172A"        # slate-900
        muted = "#334155"       # slate-700
        border = "rgba(15, 23, 42, 0.10)"
        accent = "#4FBFA5"      # teal pastel
        accent_hover = "#3FAE95"
        pill = "#CFEDE3"
        chip = "#BFE7DB"
    else:
        app_bg = "#F6F0FF"      # lavender very light
        sidebar_bg = "#EEE3FF"  # lavender light
        card_bg = "#FFFFFF"
        text = "#0F172A"
        muted = "#334155"
        border = "rgba(15, 23, 42, 0.10)"
        accent = "#A78BFA"      # purple pastel
        accent_hover = "#9373F6"
        pill = "#E7DAFF"
        chip = "#DCCBFF"

    st.markdown(
        f"""
        <style>
        /* App background */
        .stApp {{
            background: {app_bg};
            color: {text};
        }}

        /* Main content card */
        section.main > div {{
            max-width: 940px;
            margin: 0 auto;
            padding-top: 1.0rem;
            padding-bottom: 1.0rem;
        }}

        .mainCard {{
            background: {card_bg};
            border: 1px solid {border};
            border-radius: 18px;
            padding: 16px 16px 8px 16px;
            box-shadow: 0 10px 30px rgba(15,23,42,0.06);
            margin-bottom: 14px;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background: {sidebar_bg};
            border-right: 1px solid {border};
        }}
        [data-testid="stSidebar"] * {{
            color: {text} !important;
        }}

        /* Titles */
        h1, h2, h3, h4 {{
            color: {text} !important;
        }}
        .subtle {{
            color: {muted};
            opacity: 0.9;
        }}

        /* Radio group container */
        div[role="radiogroup"] {{
            background: {card_bg};
            border: 1px solid {border};
            padding: 0.6rem 0.7rem;
            border-radius: 14px;
        }}

        /* Inputs */
        .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {{
            background: #FFFFFF !important;
            border: 1px solid {border} !important;
            color: {text} !important;
            border-radius: 14px !important;
        }}
        .stTextArea textarea::placeholder, .stTextInput input::placeholder {{
            color: rgba(15,23,42,0.45) !important;
        }}

        /* Buttons - solid pastel */
        .stButton > button {{
            background: {accent} !important;
            color: white !important;
            border: 0 !important;
            border-radius: 14px !important;
            padding: 0.58rem 1.05rem !important;
            font-weight: 800 !important;
            box-shadow: 0 10px 24px rgba(15,23,42,0.08);
            transition: transform .08s ease, box-shadow .2s ease, background .15s ease;
        }}
        .stButton > button:hover {{
            background: {accent_hover} !important;
            transform: translateY(-1px);
            box-shadow: 0 14px 30px rgba(15,23,42,0.10);
        }}
        .stButton > button:active {{
            transform: translateY(0px) scale(0.99);
        }}

        /* Secondary buttons */
        .stButton button[kind="secondary"] {{
            background: {pill} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            box-shadow: none !important;
        }}

        /* Alerts */
        [data-testid="stAlert"] {{
            border-radius: 14px;
            border: 1px solid {border};
            background: {card_bg};
            color: {text};
        }}

        /* Code blocks */
        code, pre {{
            border-radius: 14px !important;
            background: #FFFFFF !important;
            border: 1px solid {border} !important;
            color: {text} !important;
        }}

        /* Divider */
        hr {{
            border-color: {border};
        }}

        /* Small caption */
        .stCaption {{
            color: {muted} !important;
            opacity: 0.85;
        }}

        /* Small chip badge */
        .chip {{
            display: inline-block;
            padding: 6px 10px;
            border-radius: 999px;
            background: {chip};
            border: 1px solid {border};
            font-weight: 800;
            font-size: 12.5px;
            color: {text};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# =========================
#  APP
# =========================
st.set_page_config(page_title="Crypto App", layout="centered")

choice = st.sidebar.radio(
    "Chọn thuật toán",
    ["Playfair Cipher", "RSA"],
    index=0
)

apply_pastel_theme("playfair" if choice == "Playfair Cipher" else "rsa")

st.sidebar.markdown("---")

if choice == "Playfair Cipher":
    playfair_module.render()
else:
    rsa_module.render()
