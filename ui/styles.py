import streamlit as st


PALETTE = {
    "accent": "#805080",
    "hover": "#693D69",

    "light_bg": "#EAE0ED",
    "light_sidebar": "#D8C6DC",
    "light_surface": "#F2EAF3",
    "light_alt": "#DDCEDF",
    "light_input": "#F4EDF5",

    "dark_bg": "#281B2D",
    "dark_sidebar": "#35243B",
    "dark_surface": "#403047",
    "dark_alt": "#503B58",
    "dark_input": "#493650",

    "text_light": "#302438",
    "text_dark": "#F7EFF9",
    "muted_light": "#66556D",
    "muted_dark": "#D3C4D9",
    "border_light": "#C6B0CC",
    "border_dark": "#69536F",
}


def get_appearance_settings():

    st.sidebar.title("🎨 Appearance")

    mode = st.sidebar.radio(
        "Display mode",
        ["Light", "Dark"],
        horizontal=True,
        key="display_mode",
    )

    return mode, "Plum Lavender", PALETTE


def apply_theme(mode, palette):

    """Apply coordinated colours throughout the application."""

    if mode == "Light":

        theme = {
            "bg": palette["light_bg"],
            "sidebar": palette["light_sidebar"],
            "surface": palette["light_surface"],
            "alt": palette["light_alt"],
            "input": palette["light_input"],
            "text": palette["text_light"],
            "muted": palette["muted_light"],
            "border": palette["border_light"],
        }

    else:

        theme = {
            "bg": palette["dark_bg"],
            "sidebar": palette["dark_sidebar"],
            "surface": palette["dark_surface"],
            "alt": palette["dark_alt"],
            "input": palette["dark_input"],
            "text": palette["text_dark"],
            "muted": palette["muted_dark"],
            "border": palette["border_dark"],
        }

    css = """
    <style>

    :root {
        --app-bg: __BG__;
        --app-sidebar: __SIDEBAR__;
        --app-surface: __SURFACE__;
        --app-alt: __ALT__;
        --app-input: __INPUT__;

        --app-text: __TEXT__;
        --app-muted: __MUTED__;
        --app-border: __BORDER__;

        --app-accent: __ACCENT__;
        --app-hover: __HOVER__;
    }



    html,
    body,
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {

        background: var(--app-bg) !important;
        color: var(--app-text) !important;
    }


    [data-testid="stMainBlockContainer"],
    .main .block-container {

        background: transparent !important;
        color: var(--app-text) !important;

        max-width: 1250px;

        padding-top: 2rem;
        padding-bottom: 3rem;
    }



    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"] {

        background: var(--app-sidebar) !important;
        color: var(--app-text) !important;

        border-right: 1px solid var(--app-border);
    }



    [data-testid="stHeader"] {

        background: transparent !important;
    }



    h1, h2, h3, h4, h5, p, label, li,
    [data-testid="stMarkdownContainer"] {

        color: var(--app-text);
    }

    [data-testid="stCaptionContainer"] {

        color: var(--app-muted);
    }



    input,
    textarea,
    [data-baseweb="input"],
    [data-baseweb="input"] > div,
    [data-testid="stTextInput"] input,
    [data-testid="stSearchbox"] input {

        background-color: var(--app-input) !important;
        color: var(--app-text) !important;

        border-color: var(--app-border) !important;

        -webkit-text-fill-color: var(--app-text) !important;
        caret-color: var(--app-accent) !important;
    }


    input::placeholder,
    textarea::placeholder {

        color: var(--app-muted) !important;
        opacity: 1 !important;
    }



    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [role="listbox"],
    [role="option"] {

        background-color: var(--app-surface) !important;
        color: var(--app-text) !important;
    }

    [role="option"]:hover {

        background-color: var(--app-alt) !important;
    }



    [data-baseweb="select"] > div {

        background-color: var(--app-input) !important;
        color: var(--app-text) !important;

        border-color: var(--app-border) !important;
    }



    [data-testid="stMetric"] {

        background: var(--app-surface) !important;

        border: 1px solid var(--app-border);

        padding: 12px 14px;

        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] p {

        color: var(--app-muted) !important;
    }

    [data-testid="stMetricValue"] {

        color: var(--app-text) !important;
    }



    [data-testid="stVerticalBlockBorderWrapper"] {

        background: var(--app-surface) !important;

        border: 1px solid var(--app-border);

        border-radius: 16px;
    }



    [data-testid="stExpander"] {

        background: var(--app-surface) !important;

        border: 1px solid var(--app-border);

        border-radius: 12px;
    }



    .stButton > button[kind="primary"] {

        background: var(--app-accent) !important;
        border-color: var(--app-accent) !important;

        color: white !important;

        border-radius: 10px;
        font-weight: 700;
    }

    .stButton > button[kind="primary"]:hover {

        background: var(--app-hover) !important;
        border-color: var(--app-hover) !important;

        color: white !important;
    }



    .movie-poster {

        position: relative;

        display: flex;
        flex-direction: column;
        justify-content: space-between;

        min-height: 320px;
        padding: 22px;

        overflow: hidden;
        border-radius: 16px;

        color: white;

        background: linear-gradient(
            145deg,
            var(--poster-a),
            var(--poster-b)
        );

        border: 1px solid rgba(255,255,255,.16);

        isolation: isolate;
    }

    .movie-poster:before {

        content: "";

        position: absolute;

        width: 230px;
        height: 230px;

        right: -75px;
        top: -65px;

        border: 1px solid rgba(255,255,255,.22);

        border-radius: 50%;

        box-shadow:
            0 0 0 24px rgba(255,255,255,.035),
            0 0 0 50px rgba(255,255,255,.025);

        z-index: -1;
    }

    .movie-poster:after {

        content: "";

        position: absolute;

        width: 170px;
        height: 170px;

        left: -85px;
        bottom: -95px;

        border-radius: 50%;

        background: rgba(255,255,255,.09);

        z-index: -1;
    }

    .poster-kicker {

        font-size: .70rem;
        letter-spacing: .20em;

        text-transform: uppercase;

        opacity: .82;
        font-weight: 700;
    }

    .poster-title {

        font-family: Georgia, "Times New Roman", serif;

        font-size: clamp(1.45rem, 2.4vw, 2.15rem);

        line-height: 1.08;
        font-weight: 700;

        text-transform: uppercase;
        overflow-wrap: anywhere;

        text-shadow: 0 2px 12px rgba(0,0,0,.24);

        margin: 20px 0 12px;
    }

    .poster-year {

        font-size: .92rem;
        letter-spacing: .18em;
        opacity: .9;
    }

    .poster-bottom {

        display: flex;
        flex-wrap: wrap;

        gap: 7px;
        margin-top: 24px;
    }

    .poster-tag {

        display: inline-block;

        padding: 5px 9px;

        border: 1px solid rgba(255,255,255,.45);
        border-radius: 20px;

        background: rgba(0,0,0,.13);

        font-size: .68rem;
        letter-spacing: .06em;

        text-transform: uppercase;
    }

    .poster-score {

        margin-top: 15px;

        font-size: .82rem;
        font-weight: 700;

        letter-spacing: .08em;
    }

    </style>
    """


    values = {
        "__BG__": theme["bg"],
        "__SIDEBAR__": theme["sidebar"],
        "__SURFACE__": theme["surface"],
        "__ALT__": theme["alt"],
        "__INPUT__": theme["input"],

        "__TEXT__": theme["text"],
        "__MUTED__": theme["muted"],
        "__BORDER__": theme["border"],

        "__ACCENT__": palette["accent"],
        "__HOVER__": palette["hover"],
    }

    for key, value in values.items():

        css = css.replace(key, value)

    st.markdown(
        css,
        unsafe_allow_html=True
    )