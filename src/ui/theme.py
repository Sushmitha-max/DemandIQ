import streamlit as st


BACKGROUND = "#0B0D10"
PANEL = "#15191F"
CARD = "#1B2028"
BORDER = "#303743"
ORANGE = "#F28C28"
PRIMARY_TEXT = "#F4F5F7"
SECONDARY_TEXT = "#AAB2BF"


def apply_theme():
    """Apply the shared DemandIQ dark Streamlit theme."""

    st.markdown(
        f"""
        <style>
        :root {{
            --dq-bg:{BACKGROUND};
            --dq-panel:{PANEL};
            --dq-card:{CARD};
            --dq-border:{BORDER};
            --dq-muted:{SECONDARY_TEXT};
            --dq-orange:{ORANGE};
        }}
        .stApp {{
            background:var(--dq-bg);
            color:{PRIMARY_TEXT};
        }}
        [data-testid="stHeader"] {{
            background:rgba(11,13,16,.92);
        }}
        .block-container {{
            padding-top:1.05rem;
            padding-bottom:1.3rem;
            max-width:1500px;
        }}
        section[data-testid="stSidebar"] {{
            background:{PANEL};
            border-right:1px solid var(--dq-border);
        }}
        section[data-testid="stSidebar"] .block-container {{
            padding-top:.9rem;
        }}
        section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
            gap:.5rem;
        }}
        section[data-testid="stSidebar"] h3 {{
            font-size:.92rem;
            margin:.15rem 0;
        }}
        section[data-testid="stSidebar"] [data-testid="stForm"] {{
            border:0;
            padding:0;
        }}
        .dq-brand {{
            display:flex;
            align-items:center;
            gap:12px;
            padding:2px 0 13px;
            border-bottom:1px solid var(--dq-border);
            margin-bottom:17px;
        }}
        .dq-mark {{
            width:38px;
            height:38px;
            border-radius:10px;
            background:var(--dq-orange);
            color:#11151B;
            display:flex;
            align-items:center;
            justify-content:center;
            font-size:19px;
            font-weight:900;
        }}
        .dq-brand-name {{
            color:{PRIMARY_TEXT};
            font-size:23px;
            font-weight:800;
            letter-spacing:.4px;
            line-height:1.05;
        }}
        .dq-brand-sub {{
            color:var(--dq-muted);
            font-size:10px;
            margin-top:4px;
            letter-spacing:.7px;
            text-transform:uppercase;
        }}
        .main-title {{
            color:{PRIMARY_TEXT};
            font-size:27px;
            line-height:1.15;
            font-weight:750;
            margin:0 0 3px;
        }}
        .main-subtitle {{
            color:var(--dq-muted);
            font-size:13px;
            margin:0 0 15px;
        }}
        .section-title {{
            color:{PRIMARY_TEXT};
            font-size:17px;
            font-weight:700;
            margin-top:15px;
            margin-bottom:8px;
        }}
        .metric-card {{
            background:var(--dq-card);
            border:1px solid var(--dq-border);
            border-radius:10px;
            padding:13px 15px;
            min-height:86px;
        }}
        .metric-label {{
            color:var(--dq-muted);
            font-size:11px;
            font-weight:600;
            letter-spacing:.3px;
            margin-bottom:7px;
            text-transform:uppercase;
        }}
        .metric-value {{
            color:var(--dq-orange);
            font-size:23px;
            line-height:1.15;
            font-weight:780;
            overflow-wrap:anywhere;
        }}
        .insight-card {{
            background:var(--dq-panel);
            border:1px solid var(--dq-border);
            border-left:3px solid var(--dq-orange);
            border-radius:8px;
            padding:10px 13px;
            margin-bottom:8px;
            color:{PRIMARY_TEXT};
            font-size:13px;
        }}
        div[data-testid="stDataFrame"] {{
            border:1px solid var(--dq-border);
            border-radius:8px;
        }}
        div.stDownloadButton > button,
        div.stFormSubmitButton > button {{
            background:var(--dq-orange);
            color:#11151B;
            border:0;
            border-radius:7px;
            font-weight:700;
        }}
        div.stDownloadButton > button:hover,
        div.stFormSubmitButton > button:hover {{
            background:#FFA552;
            color:#11151B;
        }}
        div[data-testid="stExpander"] {{
            border:1px solid var(--dq-border);
            border-radius:8px;
            background:rgba(21,25,31,.5);
        }}
        .dq-note {{
            color:var(--dq-muted);
            font-size:11px;
            margin:-5px 0 10px;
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
