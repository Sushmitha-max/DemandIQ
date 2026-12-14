import streamlit as st


BACKGROUND = "#080A0D"
SIDEBAR = "#101318"
PANEL = "#11151B"
CARD = "#171C24"
BORDER = "#343B46"
ORANGE = "#C65A0A"
HIGHLIGHT = "#E87516"
HOVER = "#F08A24"
PRIMARY_TEXT = "#F5F6F8"
SECONDARY_TEXT = "#AAB2BF"


def apply_theme():
    """Apply the shared DemandIQ dark Streamlit theme."""

    st.markdown(
        f"""
        <style>
        :root {{
            --dq-bg:{BACKGROUND};
            --dq-sidebar:{SIDEBAR};
            --dq-panel:{PANEL};
            --dq-card:{CARD};
            --dq-border:{BORDER};
            --dq-muted:{SECONDARY_TEXT};
            --dq-orange:{ORANGE};
            --dq-highlight:{HIGHLIGHT};
            --dq-hover:{HOVER};
        }}
        .stApp {{
            background:var(--dq-bg);
            color:{PRIMARY_TEXT};
        }}
        [data-testid="stHeader"] {{
            background:{BACKGROUND};
            display:none;
        }}
        [data-testid="stToolbar"] {{
            visibility:hidden;
            display:none;
        }}
        .block-container {{
            padding:0.45rem 1.25rem 1rem;
            max-width:none;
        }}
        [data-testid="stMainBlockContainer"] {{
            padding-top:.45rem;
        }}
        section[data-testid="stSidebar"] {{
            background:var(--dq-sidebar);
            border-right:1px solid var(--dq-border);
            min-width:220px;
            max-width:220px;
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding:0.75rem 0.75rem 0.5rem;
        }}
        section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
            gap:.38rem;
        }}
        section[data-testid="stSidebar"] h3 {{
            font-size:.92rem;
            margin:.1rem 0 .35rem;
            color:{PRIMARY_TEXT};
        }}
        section[data-testid="stSidebar"] [data-testid="stForm"] {{
            border:0;
            padding:0;
        }}
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
            min-height:34px;
            border-radius:6px;
            padding:6px 8px;
            margin:1px 0;
        }}
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {{
            background:var(--dq-orange);
            color:#FFFFFF;
        }}
        section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {{
            color:#FFFFFF;
            font-weight:750;
        }}
        section[data-testid="stSidebar"] [data-testid="stRadio"] input {{
            accent-color:var(--dq-highlight);
        }}
        .dq-brand {{
            display:flex;
            align-items:center;
            gap:10px;
            padding:2px 0 10px;
            border-bottom:1px solid var(--dq-border);
            margin-bottom:12px;
        }}
        .dq-mark {{
            width:34px;
            height:34px;
            border-radius:8px;
            background:var(--dq-orange);
            color:#FFFFFF;
            display:flex;
            align-items:center;
            justify-content:center;
            font-size:17px;
            font-weight:900;
        }}
        .dq-brand-name {{
            color:{PRIMARY_TEXT};
            font-size:21px;
            font-weight:800;
            letter-spacing:.4px;
            line-height:1.05;
        }}
        .dq-brand-sub {{
            color:var(--dq-muted);
            font-size:8.5px;
            margin-top:3px;
            letter-spacing:.5px;
            text-transform:uppercase;
        }}
        .main-title {{
            color:{PRIMARY_TEXT};
            font-size:24px;
            line-height:1.15;
            font-weight:750;
            margin:0 0 4px 0;
            display:block;
            position:relative;
            z-index:2;
            opacity:1;
            overflow:visible;
        }}
        .main-header {{
            display:block;
            width:100%;
            margin:0 0 10px 0;
            padding:0;
        }}
        .main-subtitle {{
            color:var(--dq-muted);
            font-size:12px;
            margin:2px 0 8px;
        }}
        .section-title {{
            color:{PRIMARY_TEXT};
            font-size:15px;
            font-weight:700;
            margin:8px 0 6px;
        }}
        .metric-card {{
            background:var(--dq-card);
            border:1px solid var(--dq-border);
            border-radius:8px;
            padding:9px 11px;
            min-height:72px;
        }}
        .metric-label {{
            color:var(--dq-muted);
            font-size:9.5px;
            font-weight:600;
            letter-spacing:.3px;
            margin-bottom:5px;
            text-transform:uppercase;
        }}
        .metric-value {{
            color:var(--dq-highlight);
            font-size:19px;
            line-height:1.15;
            font-weight:780;
            overflow-wrap:anywhere;
        }}
        .insight-card {{
            background:var(--dq-panel);
            border:1px solid var(--dq-border);
            border-left:3px solid var(--dq-orange);
            border-radius:8px;
            padding:8px 10px;
            margin-bottom:6px;
            color:{PRIMARY_TEXT};
            font-size:12px;
        }}
        div[data-testid="stDataFrame"] {{
            border:1px solid var(--dq-border);
            border-radius:8px;
            background:var(--dq-panel);
        }}
        div.stDownloadButton > button,
        div.stFormSubmitButton > button {{
            background:var(--dq-orange);
            color:#FFFFFF;
            border:0;
            border-radius:7px;
            font-weight:700;
            min-height:34px;
        }}
        div.stDownloadButton > button:hover,
        div.stFormSubmitButton > button:hover {{
            background:var(--dq-hover);
            color:#11151B;
        }}
        div[data-testid="stExpander"] {{
            border:1px solid var(--dq-border);
            border-radius:8px;
            background:var(--dq-panel);
            margin-top:6px;
        }}
        div[data-testid="stPlotlyChart"] {{
            border-radius:8px;
            background:var(--dq-panel);
            padding:0;
            box-shadow:inset 0 0 0 1px var(--dq-border);
        }}
        div[data-testid="stMetric"] {{
            background:var(--dq-card);
            border:1px solid var(--dq-border);
            border-radius:8px;
        }}
        div[data-testid="stFormSubmitButton"] button {{
            background:{ORANGE};
        }}
        section[data-testid="stSidebar"] div[data-testid="stButton"] button {{
            border:1px solid var(--dq-border);
            background:{PANEL};
            color:{PRIMARY_TEXT};
            min-height:34px;
        }}
        section[data-testid="stSidebar"] div[data-testid="stButton"] button:hover {{
            border-color:{HOVER};
            color:{HOVER};
        }}
        .dq-note {{
            color:var(--dq-muted);
            font-size:9.5px;
            margin:-3px 0 7px;
        }}
        .dq-filter-count {{
            position:sticky;
            bottom:0;
            padding:8px 10px;
            margin-top:10px;
            border:1px solid var(--dq-border);
            border-radius:7px;
            background:{CARD};
            color:{SECONDARY_TEXT};
            font-size:11px;
        }}
        hr {{
            border-color:var(--dq-border);
        }}
        @media(max-width:900px) {{
            .block-container{{padding-top:.7rem;}}
            .main-title{{font-size:23px;}}
            .metric-value{{font-size:20px;}}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
