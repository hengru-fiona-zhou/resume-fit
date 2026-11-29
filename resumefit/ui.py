"""Visual styling for the Streamlit app."""

import streamlit as st


def inject_ios_theme() -> None:
    """Apply a light iOS-inspired glass theme without changing app behavior."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: light;
            --rf-ink: #182033;
            --rf-muted: #667085;
            --rf-blue: #0a84ff;
            --rf-indigo: #5e5ce6;
            --rf-glass: rgba(255, 255, 255, 0.58);
            --rf-border: rgba(255, 255, 255, 0.76);
            --rf-shadow: 0 24px 70px rgba(58, 76, 118, 0.13);
        }

        html, body, [class*="st-"] {
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display",
                "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
        }

        .stApp {
            color: var(--rf-ink);
            background:
                radial-gradient(circle at 4% 2%, rgba(92, 181, 255, 0.42), transparent 27rem),
                radial-gradient(circle at 94% 11%, rgba(182, 151, 255, 0.36), transparent 30rem),
                radial-gradient(circle at 55% 96%, rgba(115, 223, 213, 0.25), transparent 28rem),
                linear-gradient(145deg, #f7fbff 0%, #f7f5ff 48%, #f1f8ff 100%);
            background-attachment: fixed;
        }

        [data-testid="stHeader"] {
            background: rgba(255, 255, 255, 0.30);
            backdrop-filter: blur(24px) saturate(170%);
            -webkit-backdrop-filter: blur(24px) saturate(170%);
            border-bottom: 1px solid rgba(255, 255, 255, 0.52);
        }

        [data-testid="stSidebar"] {
            background: rgba(242, 247, 255, 0.54);
            backdrop-filter: blur(30px) saturate(170%);
            -webkit-backdrop-filter: blur(30px) saturate(170%);
            border-right: 1px solid rgba(255, 255, 255, 0.70);
        }

        [data-testid="stSidebar"] > div:first-child {
            background: transparent;
            padding-top: 2rem;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 1240px;
            padding-top: 3.2rem;
            padding-bottom: 5rem;
        }

        .rf-hero {
            position: relative;
            overflow: hidden;
            padding: 2.2rem 2.35rem 2.3rem;
            margin-bottom: 1.35rem;
            border: 1px solid var(--rf-border);
            border-radius: 32px;
            background: linear-gradient(125deg, rgba(255, 255, 255, 0.72), rgba(255, 255, 255, 0.38));
            box-shadow: var(--rf-shadow);
            backdrop-filter: blur(30px) saturate(170%);
            -webkit-backdrop-filter: blur(30px) saturate(170%);
        }

        .rf-hero::after {
            content: "";
            position: absolute;
            width: 260px;
            height: 260px;
            right: -70px;
            top: -110px;
            border-radius: 50%;
            background: linear-gradient(145deg, rgba(10, 132, 255, 0.40), rgba(94, 92, 230, 0.26));
            filter: blur(2px);
        }

        .rf-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.38rem 0.72rem;
            border-radius: 999px;
            color: #0066cc;
            background: rgba(10, 132, 255, 0.11);
            border: 1px solid rgba(10, 132, 255, 0.16);
            font-size: 0.78rem;
            font-weight: 650;
            letter-spacing: 0.02em;
        }

        .rf-hero h1 {
            position: relative;
            z-index: 1;
            max-width: 760px;
            margin: 0.85rem 0 0.55rem;
            color: #12192b;
            font-size: clamp(2.25rem, 5vw, 4.25rem);
            line-height: 0.98;
            letter-spacing: -0.055em;
            font-weight: 760;
        }

        .rf-hero h1 span {
            background: linear-gradient(95deg, var(--rf-blue), var(--rf-indigo));
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .rf-hero p {
            position: relative;
            z-index: 1;
            max-width: 680px;
            margin: 0;
            color: var(--rf-muted);
            font-size: 1.02rem;
            line-height: 1.6;
        }

        .rf-side-brand {
            display: flex;
            align-items: center;
            gap: 0.7rem;
            margin-bottom: 1.55rem;
        }

        .rf-side-icon {
            display: grid;
            place-items: center;
            width: 42px;
            height: 42px;
            border-radius: 13px;
            color: white;
            font-size: 1.25rem;
            background: linear-gradient(145deg, var(--rf-blue), var(--rf-indigo));
            box-shadow: 0 10px 24px rgba(45, 112, 220, 0.30);
        }

        .rf-side-name {
            color: var(--rf-ink);
            font-size: 1.08rem;
            font-weight: 720;
            letter-spacing: -0.025em;
        }

        .rf-side-caption {
            color: var(--rf-muted);
            font-size: 0.76rem;
        }

        .rf-step {
            margin: 0 0 0.25rem;
            color: #5271a6;
            font-size: 0.70rem;
            font-weight: 750;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }

        h1, h2, h3 {
            color: var(--rf-ink) !important;
            letter-spacing: -0.035em !important;
        }

        h2 { font-weight: 720 !important; }
        h3 { font-weight: 680 !important; }

        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid var(--rf-border) !important;
            border-radius: 25px !important;
            background: var(--rf-glass) !important;
            box-shadow: 0 18px 50px rgba(56, 75, 114, 0.10) !important;
            backdrop-filter: blur(26px) saturate(170%);
            -webkit-backdrop-filter: blur(26px) saturate(170%);
            transition: transform 180ms ease, box-shadow 180ms ease;
        }

        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 22px 58px rgba(56, 75, 114, 0.13) !important;
        }

        [data-testid="stMetric"] {
            min-height: 128px;
            padding: 1.15rem 1.25rem;
            border: 1px solid rgba(255, 255, 255, 0.80);
            border-radius: 21px;
            background: rgba(255, 255, 255, 0.52);
            box-shadow: 0 13px 34px rgba(56, 75, 114, 0.08);
            backdrop-filter: blur(20px) saturate(160%);
            -webkit-backdrop-filter: blur(20px) saturate(160%);
        }

        [data-testid="stMetricLabel"] p {
            color: var(--rf-muted);
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: var(--rf-ink);
            letter-spacing: -0.045em;
        }

        [data-baseweb="input"] > div,
        [data-baseweb="textarea"] > div,
        [data-testid="stFileUploaderDropzone"] {
            border: 1px solid rgba(119, 140, 178, 0.20) !important;
            border-radius: 16px !important;
            background: rgba(255, 255, 255, 0.58) !important;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.82);
            transition: border-color 160ms ease, box-shadow 160ms ease;
        }

        [data-baseweb="input"] > div:focus-within,
        [data-baseweb="textarea"] > div:focus-within {
            border-color: rgba(10, 132, 255, 0.58) !important;
            box-shadow: 0 0 0 4px rgba(10, 132, 255, 0.10) !important;
        }

        [data-testid="stFileUploaderDropzone"] button,
        [data-testid="stBaseButton-secondary"] {
            border: 1px solid rgba(107, 124, 158, 0.18) !important;
            border-radius: 999px !important;
            color: #33517d !important;
            background: rgba(255, 255, 255, 0.60) !important;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
        }

        [data-testid="stBaseButton-primary"] {
            min-height: 3rem;
            border: 0 !important;
            border-radius: 999px !important;
            color: white !important;
            font-weight: 680 !important;
            background: linear-gradient(105deg, var(--rf-blue), var(--rf-indigo)) !important;
            box-shadow: 0 12px 28px rgba(44, 105, 218, 0.28) !important;
            transition: transform 160ms ease, box-shadow 160ms ease;
        }

        [data-testid="stBaseButton-primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 15px 34px rgba(44, 105, 218, 0.36) !important;
        }

        button:disabled {
            opacity: 0.52 !important;
        }

        [data-baseweb="tab-list"] {
            width: fit-content;
            gap: 0.25rem;
            padding: 0.28rem;
            border-radius: 14px;
            background: rgba(230, 237, 249, 0.60);
        }

        [data-baseweb="tab"] {
            min-height: 2.25rem;
            padding: 0.25rem 0.85rem;
            border-radius: 11px;
        }

        [aria-selected="true"][data-baseweb="tab"] {
            background: rgba(255, 255, 255, 0.88);
            box-shadow: 0 4px 12px rgba(55, 74, 112, 0.10);
        }

        [data-baseweb="tab-highlight"] { display: none; }

        [data-testid="stExpander"] details {
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.78) !important;
            border-radius: 21px !important;
            background: rgba(255, 255, 255, 0.54) !important;
            box-shadow: 0 14px 38px rgba(56, 75, 114, 0.09);
            backdrop-filter: blur(22px) saturate(160%);
            -webkit-backdrop-filter: blur(22px) saturate(160%);
        }

        [data-testid="stAlert"] {
            border: 1px solid rgba(255, 255, 255, 0.70);
            border-radius: 17px;
            background: rgba(255, 255, 255, 0.48);
            backdrop-filter: blur(18px) saturate(160%);
            -webkit-backdrop-filter: blur(18px) saturate(160%);
        }

        [data-testid="stCheckbox"] {
            padding: 0.58rem 0.68rem;
            border-radius: 14px;
            transition: background 150ms ease;
        }

        [data-testid="stCheckbox"]:hover {
            background: rgba(255, 255, 255, 0.44);
        }

        [data-testid="stCaptionContainer"] {
            color: var(--rf-muted);
        }

        hr {
            border-color: rgba(104, 124, 160, 0.14) !important;
        }

        @media (max-width: 768px) {
            [data-testid="stMainBlockContainer"] { padding-top: 1.5rem; }
            .rf-hero { padding: 1.55rem; border-radius: 25px; }
            .rf-hero::after { opacity: 0.55; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <section class="rf-hero">
            <div class="rf-badge">✦ Truth-first AI tailoring</div>
            <h1>Tailor smarter.<br><span>Stay truthful.</span></h1>
            <p>Compare your real experience with a target role, understand the gaps,
            and refine the strongest evidence—without inventing credentials.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    st.markdown(
        """
        <div class="rf-side-brand">
            <div class="rf-side-icon">R</div>
            <div>
                <div class="rf-side-name">ResumeFit</div>
                <div class="rf-side-caption">Explainable resume tailoring</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def step_label(number: int, label: str) -> None:
    st.markdown(
        '<div class="rf-step">Step {:02d} · {}</div>'.format(number, label),
        unsafe_allow_html=True,
    )

