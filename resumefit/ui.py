"""Visual styling for the Streamlit app."""

import streamlit as st


def inject_ios_theme() -> None:
    """Place translucent surfaces over a continuous dusk-sky gradient."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: light;
            --rf-font: -apple-system, BlinkMacSystemFont, "SF Pro Text",
                "Helvetica Neue", system-ui, sans-serif;
            --rf-ink: #2e2733;
            --rf-muted: #554659;
            --rf-lavender: #e7d5f1;
            --rf-pink: #f2d2e4;
            --rf-focus: #79528d;
            --rf-edge: rgba(82, 52, 90, .24);
            --rf-glass: rgba(255, 255, 255, .20);
            --rf-rim: rgba(255, 255, 255, .56);
            --rf-sheen: inset 0 1px 0 rgba(255, 255, 255, .36);
            --rf-shadow: 0 8px 24px rgba(66, 42, 79, .07);
        }

        .stApp {
            font-family: var(--rf-font);
            color: var(--rf-ink);
            background: linear-gradient(
                164deg,
                #e5dbf1 0%,
                #e6daf0 27%,
                #e8d4df 53%,
                #f3dcdf 76%,
                #f6dfdd 100%
            );
            background-attachment: fixed;
        }

        .stApp :is(h1, h2, h3, p, label, input, textarea, button),
        .stApp [data-testid="stMetricValue"] {
            font-family: var(--rf-font);
        }

        .stApp :is(h1, h2, h3) {
            color: var(--rf-ink);
            letter-spacing: -.032em;
        }

        .stApp h3 {
            font-size: 1.32rem;
            font-weight: 650;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 70rem;
            padding: 4.5rem clamp(1.25rem, 3.5vw, 3rem) 4rem;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stSidebar"] {
            background: rgba(255, 255, 255, .17);
            border-inline-end: 1px solid var(--rf-rim);
            -webkit-backdrop-filter: blur(22px);
            backdrop-filter: blur(22px);
        }

        .rf-intro,
        .st-key-rf-resume, .st-key-rf-role, .st-key-rf-report, .st-key-rf-bullets, .st-key-rf-draft,
        [data-testid="stExpander"] details {
            border: 1px solid var(--rf-rim);
            border-radius: 24px;
            background-color: var(--rf-glass);
            box-shadow: var(--rf-sheen), var(--rf-shadow);
            -webkit-backdrop-filter: blur(14px);
            backdrop-filter: blur(14px);
        }

        .rf-intro {
            padding: clamp(1.4rem, 4vw, 2.6rem);
            margin-bottom: 1.25rem;
        }

        .rf-intro h1 {
            margin: 0;
            padding: 0;
            font-size: clamp(2.2rem, 4vw, 3.3rem);
            font-weight: 700;
            line-height: 1.08;
            letter-spacing: -.05em;
        }

        .rf-intro p {
            margin: .75rem 0 0;
            color: var(--rf-muted);
            font-size: 1rem;
            line-height: 1.55;
        }

        :is(.st-key-rf-resume, .st-key-rf-role, .st-key-rf-report, .st-key-rf-bullets, .st-key-rf-draft) {
            padding: clamp(1rem, 2.5vw, 1.55rem);
        }

        [data-testid="stHorizontalBlock"]:has(.st-key-rf-resume) { gap: 1.25rem; }

        :is([data-baseweb="input"], [data-baseweb="textarea"],
            [data-testid="stFileUploaderDropzone"]) {
            border: 1px solid var(--rf-edge);
            border-radius: 16px;
            background: rgba(255, 255, 255, .12);
            box-shadow: var(--rf-sheen);
        }

        :is([data-baseweb="input"], [data-baseweb="textarea"]) > div {
            border-radius: inherit;
            background: transparent;
        }

        .stApp :is(input, textarea)::placeholder {
            color: var(--rf-muted);
            opacity: 1;
        }

        :is([data-baseweb="input"], [data-baseweb="textarea"]):focus-within {
            border-color: var(--rf-focus);
            box-shadow: 0 0 0 3px var(--rf-lavender);
        }

        :is([data-testid="stButton"], [data-testid="stDownloadButton"],
            [data-testid="stFileUploaderDropzone"]) button {
            max-width: 100%;
            padding-inline: 1rem;
            border: 1px solid var(--rf-edge);
            border-radius: 999px;
            background: rgba(255, 255, 255, .26);
            color: var(--rf-ink);
            font-weight: 600;
            box-shadow: var(--rf-sheen);
        }

        [data-testid="stButton"] button[kind="primary"] {
            min-height: 2.75rem;
            background: var(--rf-lavender);
            border-color: rgba(121, 82, 141, .32);
        }

        :is([data-testid="stButton"], [data-testid="stDownloadButton"],
            [data-testid="stFileUploaderDropzone"]) button:not(:disabled):hover {
            background: var(--rf-pink);
            border-color: rgba(156, 102, 123, .28);
            color: var(--rf-ink);
        }

        .stApp :is(button, summary):focus-visible {
            outline: 2px solid var(--rf-focus);
            outline-offset: 2px;
        }

        .stApp [data-testid="stButton"] button:disabled {
            opacity: .56;
        }

        [data-testid="stMetric"] {
            height: 100%;
            padding: .85rem 1rem;
            border: 1px solid var(--rf-edge);
            border-radius: 18px;
            background: rgba(255, 255, 255, .18);
            box-shadow: var(--rf-sheen);
        }

        [data-testid="stMetricLabel"] p {
            color: var(--rf-muted);
            font-weight: 550;
            white-space: normal;
        }

        [data-testid="stMetricValue"] {
            color: var(--rf-ink);
            font-size: clamp(1.5rem, 3vw, 2.2rem);
            line-height: 1.35;
            letter-spacing: -.045em;
            font-variant-numeric: tabular-nums;
        }

        [data-baseweb="tab-list"] {
            width: fit-content;
            max-width: 100%;
            gap: .2rem;
            padding: .25rem;
            border: 1px solid var(--rf-edge);
            border-radius: 15px;
            background: rgba(255, 255, 255, .17);
        }

        [data-baseweb="tab"] {
            height: auto;
            min-height: 2.15rem;
            padding: .32rem .65rem;
            border-radius: 11px;
        }

        [data-baseweb="tab"][aria-selected="true"] {
            background: rgba(255, 255, 255, .50);
            color: var(--rf-ink);
            box-shadow: 0 1px 5px rgba(84, 47, 91, .14);
        }

        [data-baseweb="tab-highlight"],
        [data-baseweb="tab-border"] { display: none; }

        [data-testid="stExpander"] summary {
            border-radius: 23px;
            background: transparent;
        }

        [data-testid="stExpander"] summary:hover {
            background: rgba(255, 255, 255, .20);
        }

        [data-testid="stCheckbox"] {
            padding: .35rem .55rem;
            border-radius: 12px;
        }

        [data-testid="stCheckbox"]:hover { background: rgba(231, 213, 241, .4); }

        [data-testid="stAlert"] [data-baseweb="notification"] { border-radius: 14px; }

        [data-testid="stSidebar"] [data-baseweb="notification"] {
            border: 1px solid var(--rf-edge);
            background: rgba(255, 255, 255, .22);
            color: var(--rf-ink);
        }

        .stApp [data-testid="stCaptionContainer"] p { color: var(--rf-muted); }

        .st-key-rf-word-pages {
            padding: 1rem;
            border: 1px solid var(--rf-rim);
            border-radius: 18px;
            background: rgba(255, 255, 255, .32);
        }

        .st-key-rf-word-scroll [data-testid="stImage"] img {
            border: 1px solid var(--rf-rim);
            border-radius: 3px;
            box-shadow: var(--rf-shadow);
        }

        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] { padding-inline: 1rem; }
            [data-testid="stHorizontalBlock"]:has(:is(.st-key-rf-resume, .st-key-rf-word-pages)) {
                flex-wrap: wrap;
            }
            [data-testid="stHorizontalBlock"]:has(:is(.st-key-rf-resume, .st-key-rf-word-pages)) > [data-testid="stColumn"] {
                flex: 1 1 100%;
                min-width: 0;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <section class="rf-intro">
            <h1>ResumeFit</h1>
            <p>Compare your resume with a job description and refine your most relevant experience.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
