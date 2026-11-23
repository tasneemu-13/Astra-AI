
from pathlib import Path
import base64
import streamlit as st

# -----------------------------------------------------------------------------
# AI Judiciary | About the Platform
# -----------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

EMBLEM_CANDIDATES = [
    ROOT / "national_emblem.png",
    ROOT / "assets" / "national_emblem.png",
    ROOT / "assets" / "emblem.png",
]
EMBLEM_PATH = next((p for p in EMBLEM_CANDIDATES if p.exists()), None)

st.set_page_config(
    page_title="About AI Judiciary",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# Styling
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

    /* Same navigation styling as homepage */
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

    /* About hero */
    .about-hero {
        background: linear-gradient(
            110deg,
            #12395b 0%,
            #1e628f 72%,
            #2d789e 100%
        );
        color: white;
        border-radius: 8px;
        padding: 32px;
        margin: 22px 0;
        position: relative;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(18,57,91,.12);
        transition: transform .4s ease, box-shadow .4s ease;
    }

    .about-hero:hover {
        transform: scale(1.012);
        box-shadow: 0 15px 35px rgba(18,57,91,.22);
    }

    .about-hero:after {
        content: '⚖';
        position: absolute;
        right: 5%;
        top: -35px;
        font-size: 180px;
        opacity: .08;
        transition: transform .5s ease;
    }

    .about-hero:hover:after {
        transform: scale(1.15) rotate(-5deg);
    }

    .about-hero h1 {
        color: white;
        font-size: clamp(27px, 3vw, 39px);
        font-weight: 800;
        margin: 0 0 10px;
    }

    .about-hero p {
        color: #e4eef5;
        font-size: 15px;
        line-height: 1.7;
        max-width: 850px;
        margin: 0;
    }

    .section-title {
        color: #12395b;
        font-size: 22px;
        font-weight: 800;
        margin: 27px 0 12px;
    }

    .section-description {
        color: #536b7c;
        font-size: 14px;
        line-height: 1.75;
    }

    .about-card {
        background: white;
        border: 1px solid #d9e4ec;
        border-top: 4px solid #1d5d89;
        border-radius: 8px;
        padding: 20px;
        min-height: 190px;
        box-shadow: 0 3px 12px rgba(18,57,91,.06);
        transition: transform .3s ease, box-shadow .3s ease;
    }

    .about-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 25px rgba(18,57,91,.12);
    }

    .about-card h3 {
        color: #12395b;
        font-size: 18px;
        font-weight: 800;
        margin: 5px 0 10px;
    }

    .about-card p {
        color: #536b7c;
        font-size: 13px;
        line-height: 1.7;
    }

    .module-panel {
        background: white;
        border: 1px solid #d9e4ec;
        border-left: 5px solid #d99a32;
        border-radius: 8px;
        padding: 22px;
        margin: 12px 0;
        box-shadow: 0 3px 12px rgba(18,57,91,.05);
        transition: transform .3s ease, box-shadow .3s ease;
    }

    .module-panel:hover {
        transform: translateX(4px);
        box-shadow: 0 10px 22px rgba(18,57,91,.10);
    }

    .module-panel h3 {
        color: #12395b;
        font-size: 20px;
        font-weight: 800;
        margin: 0 0 10px;
    }

    .module-panel p {
        color: #536b7c;
        font-size: 14px;
        line-height: 1.75;
    }

    .responsibility-panel {
        background: #eaf3f9;
        border: 1px solid #cbdde9;
        border-left: 5px solid #1d5d89;
        border-radius: 8px;
        padding: 20px;
        margin-top: 15px;
    }

    .responsibility-panel h3 {
        color: #12395b;
        font-size: 18px;
        font-weight: 800;
        margin-top: 0;
    }

    .responsibility-panel p {
        color: #405d72;
        font-size: 13px;
        line-height: 1.75;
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
        .about-hero, .about-hero:after,
        .about-card, .module-panel,
        .st-key-site_nav a {
            transition: none !important;
        }

        .about-hero:hover, .about-card:hover,
        .module-panel:hover, .st-key-site_nav a:hover {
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

        .about-hero {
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
            <div class="brand-title">AI JUDICIARY</div>
            <div class="brand-hi">
                कृत्रिम बुद्धिमत्ता आधारित न्यायिक सहायता मंच
            </div>
            <div class="brand-sub">
                An AI-enabled platform for judicial case analytics
                and forensic image assistance
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Navigation
# -----------------------------------------------------------------------------

with st.container(key="site_nav"):
    nav = st.columns([1, 1.5, 1.5, 1.7])

    with nav[0]:
        st.page_link("portal.py", label="HOME", icon="🏠")

    with nav[1]:
        st.page_link(
            "http://localhost:8502",
            label="JUDICIAL ANALYTICS",
            icon="⚖️",
        )

    with nav[2]:
        st.page_link(
            "http://localhost:8503",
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
# About hero
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div class="about-hero">
        <h1>About AI Judiciary</h1>
        <p>
            Building a more efficient, transparent and technology-enabled
            judicial support ecosystem through responsible applications
            of Artificial Intelligence.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Introduction
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">OUR PURPOSE</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        AI Judiciary is an academic and research initiative exploring
        how artificial intelligence and data-driven technologies can
        assist judicial administration and investigative workflows.

        The platform brings together judicial case analytics and
        forensic image assistance in a unified environment. Its aim
        is to support professionals by organizing information,
        identifying relevant patterns and reducing repetitive
        analytical work while preserving human judgment and accountability.
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Vision and mission
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">OUR VISION & MISSION</div>',
    unsafe_allow_html=True,
)

vision_col, mission_col = st.columns(2)

with vision_col:
    st.markdown(
        """
        <div class="about-card">
            <h3>⚖️ Our Vision</h3>
            <p>
                To contribute towards a more efficient, accessible and
                transparent judicial ecosystem where technology supports
                timely processes, informed review and institutional
                accountability.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with mission_col:
    st.markdown(
        """
        <div class="about-card">
            <h3>🎯 Our Mission</h3>
            <p>
                To explore practical AI-based tools for judicial data
                analysis and forensic assistance, with emphasis on
                explainability, responsible use, data quality and
                meaningful human oversight.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Objectives
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">OUR OBJECTIVES</div>',
    unsafe_allow_html=True,
)

objective_data = [
    (
        "01",
        "Judicial Efficiency",
        "Study case pendency and procedural indicators to support informed case review and administrative planning.",
    ),
    (
        "02",
        "Data-Driven Insights",
        "Organize judicial information into understandable summaries, trends and analytical indicators.",
    ),
    (
        "03",
        "Forensic Assistance",
        "Explore computer vision techniques that can help identify potential objects of interest in crime-scene images.",
    ),
    (
        "04",
        "Responsible AI",
        "Keep AI outputs explainable and subject to professional verification, human review and accountability.",
    ),
]

objective_cols = st.columns(2)

for index, item in enumerate(objective_data):
    with objective_cols[index % 2]:
        st.markdown(
            f"""
            <div class="about-card" style="margin-bottom:15px;">
                <div style="color:#d99a32;font-size:13px;font-weight:800;">
                    OBJECTIVE {item[0]}
                </div>
                <h3>{item[1]}</h3>
                <p>{item[2]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# -----------------------------------------------------------------------------
# Platform modules
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">OUR TECHNOLOGY MODULES</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="module-panel">
        <h3>⚖️ JusticeLink AI – Judicial Analytics</h3>
        <p>
            JusticeLink AI explores data-driven analysis of pending
            judicial cases. It is designed to examine available
            procedural and case-related indicators, support case
            prioritisation research and present analytical insights
            for professional review.

            The module is intended to assist administrative analysis.
            Its rankings are not legal judgments, findings of guilt
            or predictions of judicial outcomes.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="module-panel">
        <h3>🔍 CrimeVision AI – Forensic Image Assistance</h3>
        <p>
            CrimeVision AI explores computer vision-based object
            detection in crime-scene images. Its purpose is to help
            identify potential objects of interest that may require
            further examination by investigators or forensic experts.

            Detection results are preliminary visual indicators.
            They do not establish authenticity, ownership, relevance
            or evidentiary value.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Responsible AI
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">RESPONSIBLE AND HUMAN-CENTRED AI</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="responsibility-panel">
        <h3>Technology supports professionals — it does not replace them.</h3>
        <p>
            AI Judiciary is a research prototype. Its outputs must be
            interpreted and verified by qualified professionals.
            Case rankings should not independently determine hearing
            priority or judicial decisions. Object detections should
            not be treated as authenticated forensic evidence.

            The platform does not claim to guarantee unbiased outcomes.
            Data quality, model limitations, fairness assessment,
            privacy safeguards and human oversight remain essential.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Module access
# -----------------------------------------------------------------------------

st.markdown(
    '<div class="section-title">EXPLORE THE PLATFORM</div>',
    unsafe_allow_html=True,
)

access_col1, access_col2 = st.columns(2)

with access_col1:
    st.link_button(
        "Open Judicial Analytics",
        "http://localhost:8502",
        use_container_width=True,
    )

with access_col2:
    st.link_button(
        "Open Forensic Assistance",
        "http://localhost:8503",
        use_container_width=True,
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
