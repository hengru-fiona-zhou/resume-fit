"""Visual styling for the Streamlit app."""

from inspect import signature

import streamlit as st


def inject_ios_theme() -> None:
    """Set the mist-blue glass theme for ResumeFit."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: light;
            --rf-font: -apple-system, BlinkMacSystemFont, "SF Pro Text",
                "Helvetica Neue", system-ui, sans-serif;
            --rf-ink: #000000;
            --rf-muted: #33475c;
            --rf-mist: #BFDDF0;
            --rf-blue: #88A8D9;
            --rf-focus: #395b85;
            --rf-edge: rgb(43 81 117 / .28);
            --rf-glass: linear-gradient(155deg, rgb(255 255 255 / .55), rgb(255 255 255 / .20));
            --rf-rim: rgb(255 255 255 / .78);
            --rf-sheen: inset 0 1px 0 rgb(255 255 255 / .70);
            --rf-shadow: 0 8px 24px rgb(35 73 105 / .10);
        }

        .stApp {
            font-family: var(--rf-font);
            color: var(--rf-ink);
            background:
                radial-gradient(ellipse at 12% 4%, rgb(247 252 255 / .92), transparent 57%),
                linear-gradient(158deg, #e5f4fb 0%, var(--rf-mist) 58%, #dbeaf9 100%);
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
            background: var(--rf-glass);
            box-shadow: var(--rf-sheen), var(--rf-shadow);
            -webkit-backdrop-filter: blur(14px);
            backdrop-filter: blur(14px);
        }

        .rf-intro {
            padding: clamp(1.4rem, 4vw, 2.6rem);
            margin-bottom: 1.25rem;
        }

        .rf-intro h1.rf-glass-title {
            width: fit-content;
            padding: .08em .14em .17em;
            margin: -.08em -.14em -.17em;
            font-family: "Pacifico", "SignPainter", "Brush Script MT", cursive;
            font-size: clamp(2rem, 7vw, 4.35rem);
            font-weight: 400;
            line-height: 1.25;
            letter-spacing: normal;
            color: transparent;
            -webkit-text-stroke: 1.4px #678fbc;
            filter: drop-shadow(.8px 1.3px .9px rgb(60 102 151 / .32));
        }

        .rf-glass-outline {
            position: absolute;
            inline-size: 0;
            block-size: 0;
            pointer-events: none;
        }

        @property --rf-light-x {
            syntax: "<percentage>";
            inherits: false;
            initial-value: 27%;
        }

        @property --rf-light-y {
            syntax: "<percentage>";
            inherits: false;
            initial-value: 26%;
        }

        @supports ((background-clip: text) or (-webkit-background-clip: text)) {
            .rf-intro h1.rf-glass-title[data-glass-ready] {
                --rf-light-x: 27%;
                --rf-light-y: 26%;
                background:
                    radial-gradient(
                        ellipse 37% 70% at var(--rf-light-x) var(--rf-light-y),
                        #ffffff, #d6f0ff 42%, transparent 84%
                    ),
                    radial-gradient(
                        ellipse 48% 48% at calc(100% - var(--rf-light-x)) 105%,
                        var(--rf-mist), transparent 90%
                    ),
                    linear-gradient(155deg, var(--rf-mist) 13%, var(--rf-blue) 51%, #6289b7 91%);
                -webkit-background-clip: text;
                background-clip: text;
                color: transparent;
                -webkit-text-stroke: 0;
                filter:
                    url("#rf-glass-hollow")
                    drop-shadow(0 -.45px .22px rgb(255 255 255 / .82))
                    drop-shadow(.45px .9px .45px rgb(38 76 123 / .48))
                    drop-shadow(.9px 2.4px 2.6px rgb(60 102 151 / .22));
                transition: --rf-light-x 160ms ease-out, --rf-light-y 160ms ease-out;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            .rf-intro h1.rf-glass-title[data-glass-ready] { transition: none; }
        }

        @media (forced-colors: active) {
            .rf-intro h1.rf-glass-title,
            .rf-intro h1.rf-glass-title[data-glass-ready] {
                color: CanvasText;
                background: none;
                -webkit-text-stroke: 0;
                filter: none;
            }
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

        :is([data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
            [data-testid="stFileUploaderDropzone"]) {
            border: 1px solid var(--rf-edge);
            border-radius: 16px;
            background: rgb(255 255 255 / .30);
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
            box-shadow: 0 0 0 3px rgb(136 168 217 / .45);
        }

        :is([data-testid="stButton"], [data-testid="stDownloadButton"], [data-testid="stFormSubmitButton"],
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

        :is([data-testid="stButton"], [data-testid="stFormSubmitButton"]) button[kind="primary"],
        [data-testid="stDownloadButton"] button {
            min-height: 2.75rem;
            background: linear-gradient(165deg, #d6e8fb, var(--rf-blue));
            border-color: var(--rf-edge);
        }

        :is([data-testid="stButton"], [data-testid="stDownloadButton"], [data-testid="stFormSubmitButton"],
            [data-testid="stFileUploaderDropzone"]) button:not(:disabled):hover {
            background: var(--rf-mist);
            border-color: var(--rf-focus);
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
            box-shadow: 0 1px 5px rgb(35 73 105 / .16);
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

        [data-testid="stCheckbox"]:hover { background: rgb(136 168 217 / .20); }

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
    hero = """
        <section class="rf-intro">
            <h1 class="rf-glass-title">ResumeFit</h1>
            <p>Compare your resume with a job description and refine your most relevant experience.</p>
        </section>
    """
    # Streamlit versions before 1.52 can still display the glass title.
    if "unsafe_allow_javascript" not in signature(st.html).parameters:
        st.html(hero)
        return

    st.html(hero + """
        <script>
        (() => {
            const hero = document.querySelector(".rf-intro");
            const title = hero?.querySelector(".rf-glass-title");
            if (!title || title.dataset.glassReady) return;

            // Filter the joined letters as one shape so their connecting strokes have no seams.
            const svgElement = (name, attributes) => {
                const element = document.createElementNS("http://www.w3.org/2000/svg", name);
                for (const [key, value] of Object.entries(attributes)) {
                    element.setAttribute(key, value);
                }
                return element;
            };
            const outline = svgElement("svg", {
                class: "rf-glass-outline", width: "0", height: "0",
                "aria-hidden": "true", focusable: "false"
            });
            const filter = svgElement("filter", {
                id: "rf-glass-hollow", x: "-15%", y: "-25%", width: "130%", height: "150%"
            });
            filter.append(
                svgElement("feMorphology", {in: "SourceAlpha", operator: "erode", radius: "1.7", result: "inside"}),
                svgElement("feComposite", {in: "SourceGraphic", in2: "inside", operator: "out"})
            );
            outline.append(filter);
            hero.prepend(outline);
            title.dataset.glassReady = "true";

            const motion = matchMedia("(prefers-reduced-motion: reduce)");
            const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
            let frame = 0;

            hero.addEventListener("pointermove", (event) => {
                if (event.pointerType === "touch" || motion.matches) return;
                cancelAnimationFrame(frame);
                const { clientX, clientY } = event;
                frame = requestAnimationFrame(() => {
                    const box = title.getBoundingClientRect();
                    const x = 100 * (clientX - box.left) / box.width;
                    const y = 100 * (clientY - box.top) / box.height;
                    title.style.setProperty("--rf-light-x", `${clamp(x, -8, 108)}%`);
                    title.style.setProperty("--rf-light-y", `${clamp(y, 12, 86)}%`);
                });
            }, { passive: true });

            hero.addEventListener("pointerleave", () => {
                cancelAnimationFrame(frame);
                title.style.removeProperty("--rf-light-x");
                title.style.removeProperty("--rf-light-y");
            });
        })();
        </script>
    """, unsafe_allow_javascript=True)
