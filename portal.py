
from pathlib import Path
import base64
import streamlit as st
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# AI Judiciary | Shared portal homepage
# -----------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent

EMBLEM_CANDIDATES = [
    ROOT / "national_emblem.png",
    ROOT / "assets" / "national_emblem.png",
    ROOT / "assets" / "emblem.png",
]
EMBLEM_PATH = next((p for p in EMBLEM_CANDIDATES if p.exists()), None)

st.set_page_config(
    page_title="AI Judiciary | Digital Justice Platform",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# Shared styling
# -----------------------------------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');

    :root {
        --navy: #12395b;
        --blue: #1d5d89;
        --sky: #eaf3f9;
        --ink: #183247;
        --gold: #d99a32;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', 'Noto Sans Devanagari', sans-serif;
    }

    .stApp {
        background: #f4f7fa;
        color: var(--ink);
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 1rem;
        padding-bottom: 2.5rem;
    }

    .gov-strip {
        background: #12395b;
        color: white;
        padding: 7px 22px;
        border-radius: 5px 5px 0 0;
        font-size: 12px;
        letter-spacing: .2px;
    }

    .masthead {
        background: white;
        border-bottom: 4px solid #d99a32;
        padding: 18px 24px;
        display: flex;
        align-items: center;
        gap: 20px;
        box-shadow: 0 2px 10px rgba(16,48,72,.08);
    }

    .brand-title {
        color: #12395b;
        font-size: clamp(22px, 2.5vw, 32px);
        font-weight: 800;
        line-height: 1.2;
        margin: 0;
    }

    .brand-sub {
        color: #526b7e;
        font-size: 13px;
        margin-top: 5px;
    }

    .brand-hi {
        color: #294b65;
        font-family: 'Noto Sans Devanagari', sans-serif;
        font-size: 14px;
        margin-top: 4px;
    }

    .emblem {
        width: 74px;
        height: 88px;
        object-fit: contain;
    }

    .emblem-fallback {
        width: 74px;
        height: 88px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 48px;
        color: #12395b;
    }

    /* Streamlit-native navigation container */
    .st-key-site_nav {
        background: #1d5d89;
        padding: 9px 14px;
        border-radius: 0 0 5px 5px;
        margin-bottom: 18px;
    }

    .st-key-site_nav a {
        color: white !important;
        text-decoration: none !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        transition: color .25s ease, transform .25s ease;
    }

    .st-key-site_nav a:hover {
        color: #ffd27a !important;
        transform: translateY(-2px);
    }

    .hero {
        background: linear-gradient(
            110deg,
            #12395b 0%,
            #1e628f 72%,
            #2d789e 100%
        );
        color: white;
        border-radius: 8px;
        padding: 28px 30px;
        margin: 22px 0 18px;
        position: relative;
        overflow: hidden;
        transition: transform .4s ease, box-shadow .4s ease;
        box-shadow: 0 5px 15px rgba(18,57,91,.12);
    }

    .hero:hover {
        transform: scale(1.015);
        box-shadow: 0 15px 35px rgba(18,57,91,.22);
    }

    .hero:after {
        content: '⚖';
        position: absolute;
        right: 5%;
        top: -35px;
        font-size: 180px;
        opacity: .08;
        transition: transform .5s ease, opacity .5s ease;
    }

    .hero:hover:after {
        transform: scale(1.18) rotate(-5deg);
        opacity: .15;
    }

    .hero h1 {
        color: white;
        font-size: clamp(25px, 3vw, 38px);
        margin: 0 0 8px;
        font-weight: 800;
    }

    .hero p {
        color: #e4eef5;
        max-width: 760px;
        font-size: 15px;
        line-height: 1.65;
        margin: 0;
    }

    .footerbar {
        margin-top: 28px;
        background: #12395b;
        color: #dce8f0;
        border-radius: 6px;
        padding: 14px 18px;
        font-size: 12px;
        text-align: center;
    }

    @media (prefers-reduced-motion: reduce) {
        .hero, .hero:after, .st-key-site_nav a {
            transition: none !important;
        }
        .hero:hover, .st-key-site_nav a:hover {
            transform: none;
        }
    }

    @media(max-width:700px) {
        .masthead {
            padding: 14px;
            gap: 12px;
        }
        .emblem, .emblem-fallback {
            width: 55px;
            height: 68px;
        }
        .hero {
            padding: 22px 18px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Emblem
# -----------------------------------------------------------------------------

if EMBLEM_PATH:
    encoded = base64.b64encode(EMBLEM_PATH.read_bytes()).decode("ascii")
    emblem_html = (
        f'<img class="emblem" '
        f'src="data:image/png;base64,{encoded}" '
        f'alt="State Emblem of India">'
    )
else:
    emblem_html = (
        '<div class="emblem-fallback" '
        'aria-label="Emblem placeholder">⚖</div>'
    )

# -----------------------------------------------------------------------------
# Institutional header
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div class="gov-strip">
        भारत सरकार की डिजिटल न्याय व्यवस्था की भावना से प्रेरित |
        Inspired by the institutional design of Indian eCourts
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="masthead">
        {emblem_html}
        <div>
            <div class="brand-title">ASTRA AI</div>
            <div class="brand-hi">
                कृत्रिम बुद्धिमत्ता आधारित न्यायिक सहायता मंच
            </div>
            <div class="brand-sub">
               Artificial Intelligence for Smart Technology in Reasoning and Assistance
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Native navigation - works with Streamlit multipage applications
# -----------------------------------------------------------------------------

with st.container(key="site_nav"):
    nav = st.columns([1, 1.5, 1.5, 1.7])

    with nav[0]:
        st.page_link("portal.py", label="HOME", icon="🏠")

    with nav[1]:
        st.page_link(
            "https://astra-ai-two-alpha.vercel.app/",
            label="JUDICIAL ANALYTICS",
            icon="⚖️",
        )

    with nav[2]:
        st.page_link(
            "https://tasneemu-13-crimevision-ai-app-f8ul1a.streamlit.app/",
            label="FORENSIC ASSISTANCE",
            icon="🔍",
        )

    with nav[3]:
        st.page_link(
            "pages/1_About_the_Platform.py",
            label="ABOUT THE PLATFORM",
            icon="ℹ️",
        )

# -----------------------------------------------------------------------------
# Homepage hero
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>Technology for a More Efficient Justice System</h1>
        <p>
            Welcome to AI Judiciary — a unified access point for
            explainable judicial case prioritisation and AI-assisted
            forensic image analysis. These tools are intended to support
            professional review and do not replace judicial discretion
            or expert examination.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Interactive India map
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div style="text-align:center; margin:25px 0 12px;">
        <h3 style="color:#12395b; font-weight:800;">
            INDIA - JUDICIAL GEOGRAPHY
        </h3>
        <p style="color:#526b7e; font-size:13px;">
            Explore India's geographical landscape through an interactive map.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

india_map_html = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <link
        rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    />
    <style>
        html, body {
            margin: 0;
            padding: 0;
            height: 100%;
            width: 100%;
            background: #f4f7fa;
            font-family: Arial, sans-serif;
        }

        #india-map {
            height: 430px;
            width: 100%;
            border: 1px solid #d9e4ec;
            border-radius: 9px;
            box-shadow: 0 3px 12px rgba(18,57,91,0.10);
        }
    </style>
</head>
<body>
    <div id="india-map"></div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script>
        var map = L.map('india-map', {
            scrollWheelZoom: false
        }).setView([22.9734, 78.6569], 4.5);

        L.tileLayer(
            'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
            {
                attribution: '&copy; OpenStreetMap contributors',
                maxZoom: 18
            }
        ).addTo(map);

        L.marker([22.9734, 78.6569])
            .addTo(map)
            .bindPopup('<b>India</b><br>AI Judiciary Platform');

        map.setMaxBounds([
            [5, 65],
            [38, 100]
        ]);
    </script>
</body>
</html>
"""

components.html(
    india_map_html,
    height=450,
    scrolling=False,
)

# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div class="footerbar">
        AI JUDICIARY &nbsp;|&nbsp;
        Academic / research prototype &nbsp;|&nbsp;
        Not an official eCourts or Government of India website
    </div>
    """,
    unsafe_allow_html=True,
)
