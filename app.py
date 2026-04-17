import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import os
import pathlib

warnings.filterwarnings("ignore")

# 自动生成 .streamlit/config.toml（客户端首次运行时无需手动创建）
_cfg_dir = pathlib.Path(".streamlit")
_cfg_file = _cfg_dir / "config.toml"
if not _cfg_file.exists():
    _cfg_dir.mkdir(exist_ok=True)
    _cfg_file.write_text(
        "[theme]\n"
        'base = "light"\n'
        'primaryColor = "#3b82f6"\n'
        'backgroundColor = "#f0f4f8"\n'
        'secondaryBackgroundColor = "#ffffff"\n'
        'textColor = "#1e293b"\n'
        'font = "sans serif"\n'
    )

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="US Financial Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
    /* ── Global font ── */
    html, body, [class*="css"] { font-family: 'Inter', 'PingFang SC', sans-serif; }

    /* ── Main content background ── */
    .stApp { background: #f0f4f8; }
    .main .block-container { padding: 1.5rem 2rem 2rem 2rem; max-width: 1400px; }

    /* ── Sidebar dark theme ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 60%, #0f172a 100%) !important;
    }

    /* Force all sidebar text to light color */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] *,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stRadio p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [class*="st-"] {
        color: #e2e8f0 !important;
        -webkit-text-fill-color: #e2e8f0 !important;
    }

    /* Highlight selected radio item */
    [data-testid="stSidebar"] [data-testid="stRadio"] [aria-checked="true"] + div p,
    [data-testid="stSidebar"] [data-testid="stRadio"] [aria-checked="true"] ~ div p {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Filter label slightly dimmed */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
        font-size: 0.78rem;
    }

    [data-testid="stSidebar"] hr { border-color: #334155 !important; }

    /* Multiselect tag text */
    [data-testid="stSidebar"] [data-testid="stMultiSelect"] span,
    [data-testid="stSidebar"] [data-testid="stMultiSelect"] p {
        color: #cbd5e1 !important;
        -webkit-text-fill-color: #cbd5e1 !important;
    }

    /* Slider value text */
    [data-testid="stSidebar"] [data-testid="stSlider"] p,
    [data-testid="stSidebar"] [data-testid="stSlider"] span {
        color: #cbd5e1 !important;
        -webkit-text-fill-color: #cbd5e1 !important;
    }

    /* ── Gradient page title ── */
    .main-header {
        font-size: 2.1rem; font-weight: 900; margin-bottom: 0.15rem;
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 50%, #06b6d4 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        background-clip: text; display: inline-block;
    }
    .sub-header {
        font-size: 0.88rem; color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
        margin-bottom: 1.4rem; letter-spacing: 0.01em;
    }

    /* ── Section title with left gradient bar ── */
    .section-title {
        font-size: 1rem; font-weight: 700; color: #1e293b !important;
        border-left: 4px solid transparent;
        border-image: linear-gradient(180deg, #3b82f6, #06b6d4) 1;
        padding-left: 0.7rem; margin: 1.1rem 0 0.6rem 0;
        -webkit-text-fill-color: #1e293b !important;
    }

    /* ── KPI metric cards ── */
    div[data-testid="stMetric"] {
        background: white;
        border-radius: 14px;
        padding: 0.9rem 1rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 12px rgba(59,130,246,0.07);
        transition: box-shadow 0.2s;
    }
    div[data-testid="stMetric"]:hover {
        box-shadow: 0 6px 24px rgba(59,130,246,0.15);
    }
    div[data-testid="stMetric"] label {
        font-size: 0.78rem !important; color: #64748b !important; font-weight: 600;
        text-transform: uppercase; letter-spacing: 0.05em;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 1.7rem !important; font-weight: 800 !important; color: #0f172a !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: 0.82rem !important; font-weight: 600;
    }

    /* ── Chart card container ── */
    [data-testid="stPlotlyChart"] {
        background: white; border-radius: 16px;
        padding: 0.5rem; border: 1px solid #e8edf3;
        box-shadow: 0 2px 10px rgba(0,0,0,0.04);
    }

    /* ── Tab styling ── */
    .stTabs [data-baseweb="tab-list"] {
        background: #e8edf3; border-radius: 10px; padding: 3px; gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px; font-weight: 600; font-size: 0.85rem;
        color: #64748b; padding: 0.4rem 1rem;
        border: none !important; background: transparent;
    }
    .stTabs [aria-selected="true"] {
        background: white !important; color: #1e40af !important;
        box-shadow: 0 2px 8px rgba(59,130,246,0.2);
    }

    /* ── Selectbox / Multiselect ── */
    [data-testid="stSelectbox"] > div, [data-testid="stMultiSelect"] > div {
        border-radius: 10px !important;
    }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

    /* ── Info / Warning blocks ── */
    [data-testid="stAlert"] { border-radius: 12px; }

    /* ── Download Button ── */
    [data-testid="stDownloadButton"] button {
        background: linear-gradient(135deg, #1e40af, #3b82f6) !important;
        color: white !important; border: none !important;
        border-radius: 10px !important; font-weight: 600;
        padding: 0.5rem 1.5rem !important;
    }

    /* ── Sidebar radio buttons ── */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 0.4rem 0.8rem; border-radius: 8px; margin: 1px 0;
        transition: background 0.15s;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(255,255,255,0.08) !important;
    }

    /* ── Force dark text in main content area ── */
    [data-testid="stMain"] p,
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4,
    [data-testid="stMain"] h5,
    [data-testid="stMain"] li,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] strong,
    [data-testid="stMarkdownContainer"] em,
    [data-testid="stText"] { color: #1e293b !important; }

    /* Caption text */
    [data-testid="stCaptionContainer"] p { color: #64748b !important; }

    /* Ensure st.write / st.markdown text is visible */
    .element-container p { color: #1e293b; }
    .element-container strong { color: #0f172a; }

    /* ── Hide Streamlit default menu and footer ── */
    #MainMenu, footer, header { visibility: hidden; }

    /* ── Toggle switch ── */
    [data-testid="stToggle"] { accent-color: #3b82f6; }

    /* ── Number input ── */
    [data-testid="stNumberInput"] input { border-radius: 8px !important; }

    /* ── Page top brand banner ── */
    .brand-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #1e40af 100%);
        border-radius: 16px; padding: 1.4rem 2rem;
        margin-bottom: 1.5rem; color: white;
        display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 4px 20px rgba(30,64,175,0.3);
    }
    .brand-title { font-size: 1.6rem; font-weight: 900; color: white; margin: 0; }
    .brand-sub { font-size: 0.82rem; color: #93c5fd; margin-top: 2px; }
    .brand-badge {
        background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.2);
        border-radius: 20px; padding: 0.3rem 0.9rem; font-size: 0.78rem; color: #bfdbfe;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ── Constants ────────────────────────────────────────────────────────────────
SECTOR_CN = {
    10: "Energy", 15: "Materials", 20: "Industrials", 25: "Consumer Disc.",
    30: "Consumer Staples", 35: "Health Care", 40: "Financials", 45: "Info Tech",
    50: "Comm. Services", 55: "Utilities", 60: "Real Estate",
}

# Refined color palette
COLORS = [
    "#3b82f6", "#06b6d4", "#10b981", "#f59e0b", "#8b5cf6",
    "#ef4444", "#f97316", "#84cc16", "#ec4899", "#6366f1",
    "#14b8a6", "#a78bfa",
]

# Unified chart layout template
CHART_LAYOUT = dict(
    font=dict(family="Inter, PingFang SC, sans-serif", size=12, color="#374151"),
    paper_bgcolor="white",
    plot_bgcolor="white",
    margin=dict(t=48, b=36, l=12, r=12),
    legend=dict(
        bgcolor="rgba(255,255,255,0.9)", bordercolor="#e2e8f0",
        borderwidth=1, font=dict(size=11),
    ),
    xaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0", tickfont=dict(size=11)),
    yaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0", tickfont=dict(size=11)),
    hoverlabel=dict(
        bgcolor="white", bordercolor="#e2e8f0",
        font=dict(size=12, color="#1e293b"),
    ),
)


def apply_layout(fig, title="", height=360, **kwargs):
    """Apply unified chart style."""
    layout = {**CHART_LAYOUT, "height": height, **kwargs}
    if title:
        layout["title"] = dict(text=title, font=dict(size=14, color="#1e293b", weight=700), x=0.01)
    fig.update_layout(**layout)
    return fig


# ── Data Loading ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading data…")
def load_data():
    try:
        df = pd.read_csv("data/financial_data.csv")
        df["fyear"] = df["fyear"].astype(int)
        if "sector_name" not in df.columns and "gsector" in df.columns:
            df["gsector"] = pd.to_numeric(df["gsector"], errors="coerce")
            df["sector_name"] = df["gsector"].map(SECTOR_CN).fillna("Other")
        # Translate sector names to English
        cn_to_en = {
            "能源": "Energy", "原材料": "Materials", "工业": "Industrials",
            "可选消费": "Consumer Disc.", "必需消费": "Consumer Staples",
            "医疗健康": "Health Care", "金融": "Financials", "信息技术": "Info Tech",
            "通信服务": "Comm. Services", "公用事业": "Utilities",
            "房地产": "Real Estate", "其他": "Other",
        }
        if "sector_name" in df.columns:
            df["sector_name"] = df["sector_name"].replace(cn_to_en)
        return df
    except FileNotFoundError:
        return None


df_all = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="padding:1.2rem 0.5rem 0.8rem 0.5rem; text-align:center;">
            <div style="font-size:2.2rem; margin-bottom:4px;">📊</div>
            <div style="font-size:1.15rem; font-weight:900; color:white; letter-spacing:0.02em;">
                US Financial Analyzer
            </div>
            <div style="font-size:0.72rem; color:#94a3b8; margin-top:4px; letter-spacing:0.05em;">
                WRDS Compustat · 2015–2023
            </div>
        </div>
        <hr style="border-color:#334155; margin:0 0 0.8rem 0;">
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigation",
        [
            "🏠  Market Overview",
            "🔍  Company Analysis",
            "📊  Sector Comparison",
            "💹  Profitability",
            "🏦  Solvency & Liquidity",
            "📈  Growth Trends",
            "🎯  Health Score",
            "🔎  Data Explorer",
        ],
        label_visibility="collapsed",
    )

    st.markdown('<hr style="border-color:#334155; margin:0.8rem 0;">', unsafe_allow_html=True)
    st.markdown('<p style="color:#94a3b8;font-size:0.72rem;letter-spacing:0.05em;margin-bottom:0.5rem;">🎛 Global Filters</p>', unsafe_allow_html=True)

    if df_all is not None:
        year_range = st.slider(
            "📅 Year Range",
            int(df_all["fyear"].min()),
            int(df_all["fyear"].max()),
            (int(df_all["fyear"].min()), int(df_all["fyear"].max())),
        )
        all_sectors = sorted(df_all["sector_name"].dropna().unique().tolist())
        sel_sectors = st.multiselect("🏭 Sector Filter (empty = all)", all_sectors)
    else:
        year_range = (2015, 2023)
        sel_sectors = []

    st.markdown('<hr style="border-color:#334155; margin:0.8rem 0;">', unsafe_allow_html=True)
    st.markdown(
        '<p style="color:#475569;font-size:0.7rem;text-align:center;line-height:1.6;">'
        'Source: WRDS Compustat<br>Coverage: 2015–2023</p>',
        unsafe_allow_html=True,
    )

# ── Filtered dataframe ────────────────────────────────────────────────────────
if df_all is not None:
    df = df_all[
        (df_all["fyear"] >= year_range[0]) & (df_all["fyear"] <= year_range[1])
    ].copy()
    if sel_sectors:
        df = df[df["sector_name"].isin(sel_sectors)]
else:
    df = None


def no_data():
    st.warning(
        "⚠️ Data file `data/financial_data.csv` not found. "
        "Please run **01_data_acquisition.ipynb** first to generate the dataset."
    )
    with st.expander("Setup Instructions"):
        st.code(
            "# 1. Install dependencies\npip install -r requirements.txt\n\n"
            "# 2. Launch Jupyter Notebook\njupyter notebook 01_data_acquisition.ipynb\n\n"
            "# 3. Run all cells, then start the app\nstreamlit run app.py",
            language="bash",
        )
    return True


def fmt_b(v):
    if pd.isna(v):
        return "N/A"
    if abs(v) >= 1e12:
        return f"${v/1e12:.2f}T"
    if abs(v) >= 1e9:
        return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:.1f}M"
    return f"${v:,.0f}"


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — Market Overview
# ══════════════════════════════════════════════════════════════════════════════
def page_market():
    st.markdown(
        f"""<div class="brand-banner">
            <div>
                <div class="brand-title">🏠 Market Overview</div>
                <div class="brand-sub">US-listed companies · WRDS Compustat · Fiscal 2015–2023</div>
            </div>
            <div class="brand-badge">WRDS Compustat</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    latest_year = df["fyear"].max()
    dl = df[df["fyear"] == latest_year]

    # ── KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("📋 Companies", f"{df['conm'].nunique():,}")
    c2.metric("🏭 Sectors", f"{df['sector_name'].nunique()}")
    c3.metric("📅 Latest FY", str(latest_year))
    c4.metric("💰 Median ROE", f"{dl['roe'].median()*100:.1f}%")
    c5.metric("📈 Median Net Margin", f"{dl['profit_margin'].median()*100:.1f}%")

    st.markdown("---")

    # ── Row 1: Treemap + companies by sector
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown('<p class="section-title">Revenue by Sector (Treemap)</p>', unsafe_allow_html=True)
        sr = (
            dl.groupby("sector_name")
            .agg(total_rev=("revt", "sum"), n=("conm", "nunique"), margin=("profit_margin", "median"))
            .reset_index()
        )
        sr["rev_B"] = sr["total_rev"] / 1e9
        fig = px.treemap(
            sr,
            path=["sector_name"],
            values="rev_B",
            color="margin",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0.05,
            custom_data=["n", "margin"],
        )
        fig.update_traces(
            hovertemplate="<b>%{label}</b><br>Revenue: $%{value:.0f}B<br>Companies: %{customdata[0]}<br>Median Net Margin: %{customdata[1]:.1%}<extra></extra>",
            textfont=dict(size=13, family="Inter, PingFang SC, sans-serif"),
        )
        apply_layout(fig, title=f"📦 {latest_year}  Revenue by Sector ($B)", height=370,
                     margin=dict(t=48, l=0, r=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Companies by Sector</p>', unsafe_allow_html=True)
        sc = dl.groupby("sector_name")["conm"].nunique().reset_index()
        sc.columns = ["sector_name", "count"]
        sc = sc.sort_values("count")
        fig2 = go.Figure(go.Bar(
            x=sc["count"], y=sc["sector_name"], orientation="h",
            marker=dict(
                color=sc["count"],
                colorscale=[[0, "#dbeafe"], [0.5, "#60a5fa"], [1, "#1d4ed8"]],
                showscale=False,
            ),
            text=sc["count"], textposition="outside",
            hovertemplate="<b>%{y}</b><br>Companies: %{x}<extra></extra>",
        ))
        apply_layout(fig2, title="🏭 Companies by Sector", height=370,
                     margin=dict(t=48, l=0, r=30, b=0))
        st.plotly_chart(fig2, use_container_width=True)

    # ── Row 2: Top 20 + annual trend
    col1, col2 = st.columns([2, 3])
    with col1:
        st.markdown('<p class="section-title">Revenue Top 20</p>', unsafe_allow_html=True)
        t20 = dl.nlargest(20, "revt")[["conm", "sector_name", "revt"]].copy()
        t20["revt_B"] = t20["revt"] / 1e9
        fig3 = px.bar(
            t20.sort_values("revt_B"), x="revt_B", y="conm",
            color="sector_name", orientation="h",
            labels={"revt_B": "Revenue ($B)", "conm": "", "sector_name": "Sector"},
            color_discrete_sequence=COLORS,
        )
        apply_layout(fig3, title="🏆 Revenue Top 20", height=580,
                     legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center",
                                 font=dict(size=11), bgcolor="rgba(255,255,255,0.9)",
                                 bordercolor="#e2e8f0", borderwidth=1),
                     margin=dict(t=48, l=0, r=20, b=60))
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Market-wide Key Metrics — Annual Median</p>', unsafe_allow_html=True)
        yt = df.groupby("fyear").agg(
            roe=("roe", "median"), roa=("roa", "median"),
            margin=("profit_margin", "median"), cr=("current_ratio", "median"),
        ).reset_index()

        t1, t2, t3 = st.tabs(["Profitability", "Return on Assets", "Liquidity"])
        with t1:
            f4 = go.Figure()
            f4.add_trace(go.Scatter(
                x=yt["fyear"], y=yt["roe"] * 100, mode="lines+markers",
                name="ROE (%)", line=dict(color="#3b82f6", width=3),
                marker=dict(size=7), fill="tozeroy", fillcolor="rgba(59,130,246,0.08)",
            ))
            f4.add_trace(go.Scatter(
                x=yt["fyear"], y=yt["margin"] * 100, mode="lines+markers",
                name="Net Margin (%)", line=dict(color="#10b981", width=3),
                marker=dict(size=7), fill="tozeroy", fillcolor="rgba(16,185,129,0.08)",
            ))
            apply_layout(f4, height=270, yaxis_title="%",
                         legend=dict(orientation="h", y=1.12), margin=dict(t=10, b=30, l=12, r=12))
            st.plotly_chart(f4, use_container_width=True)
        with t2:
            f5 = go.Figure()
            f5.add_trace(go.Scatter(
                x=yt["fyear"], y=yt["roa"] * 100, mode="lines+markers",
                name="ROA (%)", line=dict(color="#f59e0b", width=3),
                marker=dict(size=7), fill="tozeroy", fillcolor="rgba(245,158,11,0.1)",
            ))
            apply_layout(f5, height=270, yaxis_title="%", margin=dict(t=10, b=30, l=12, r=12))
            st.plotly_chart(f5, use_container_width=True)
        with t3:
            f6 = go.Figure()
            f6.add_trace(go.Scatter(
                x=yt["fyear"], y=yt["cr"], mode="lines+markers",
                name="Current Ratio", line=dict(color="#8b5cf6", width=3),
                marker=dict(size=7), fill="tozeroy", fillcolor="rgba(139,92,246,0.1)",
            ))
            f6.add_hline(y=1.5, line_dash="dash", line_color="#ef4444",
                         line_width=1.5, annotation_text="⚠️ Warning 1.5x",
                         annotation_font_color="#ef4444")
            apply_layout(f6, height=270, yaxis_title="Ratio", margin=dict(t=10, b=30, l=12, r=12))
            st.plotly_chart(f6, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — Company Deep Dive
# ══════════════════════════════════════════════════════════════════════════════
def page_company():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">🔍 Company Analysis</div>
                <div class="brand-sub">Annual financials · KPI trends · Side-by-side comparison</div>
            </div>
            <div class="brand-badge">Company Deep Dive</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    companies = sorted(df["conm"].dropna().unique().tolist())
    default_idx = companies.index("APPLE INC") if "APPLE INC" in companies else 0

    col_a, col_b = st.columns([3, 1])
    with col_a:
        sel = st.selectbox("Select Company", companies, index=default_idx)
    with col_b:
        compare_on = st.toggle("Compare Mode", value=False)

    sel2 = None
    if compare_on:
        sel2 = st.selectbox("Compare With", [c for c in companies if c != sel], key="cmp2")

    cdf = df[df["conm"] == sel].sort_values("fyear")
    if cdf.empty:
        st.warning("No data available for this company.")
        return

    latest = cdf.iloc[-1]
    prev = cdf.iloc[-2] if len(cdf) > 1 else None

    # Company info row
    tic_val    = latest.get('tic', 'N/A')
    sector_val = latest.get('sector_name', 'N/A')
    year_val   = int(latest['fyear'])
    years_val  = len(cdf)
    st.markdown(
        f"""
        <div style="margin-bottom:1rem;">
            <h3 style="color:#0f172a;font-weight:900;font-size:1.5rem;margin-bottom:0.8rem;">{sel}</h3>
            <div style="display:flex;gap:2rem;flex-wrap:wrap;">
                <div style="background:white;border-radius:10px;padding:0.6rem 1.2rem;border:1px solid #e2e8f0;min-width:120px;">
                    <div style="color:#64748b;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">📌 Ticker</div>
                    <div style="color:#1e293b;font-size:1.1rem;font-weight:800;margin-top:2px;">{tic_val}</div>
                </div>
                <div style="background:white;border-radius:10px;padding:0.6rem 1.2rem;border:1px solid #e2e8f0;min-width:140px;">
                    <div style="color:#64748b;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">🏭 Sector</div>
                    <div style="color:#1e293b;font-size:1.1rem;font-weight:800;margin-top:2px;">{sector_val}</div>
                </div>
                <div style="background:white;border-radius:10px;padding:0.6rem 1.2rem;border:1px solid #e2e8f0;min-width:120px;">
                    <div style="color:#64748b;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">📅 Latest FY</div>
                    <div style="color:#1e293b;font-size:1.1rem;font-weight:800;margin-top:2px;">{year_val}</div>
                </div>
                <div style="background:white;border-radius:10px;padding:0.6rem 1.2rem;border:1px solid #e2e8f0;min-width:140px;">
                    <div style="color:#64748b;font-size:0.72rem;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">📊 Coverage</div>
                    <div style="color:#1e293b;font-size:1.1rem;font-weight:800;margin-top:2px;">{years_val} years</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown('<p class="section-title">Core Financial Metrics</p>', unsafe_allow_html=True)

    kpi_defs = [
        ("💰 Revenue",   "revt",         "B",  1e9,  0.01),
        ("📊 Net Income", "ni",           "B",  1e9,  0.01),
        ("🏛 Total Assets", "at",           "B",  1e9,  0.01),
        ("📈 ROE",    "roe",          "%",  0.01, 0.001),
        ("📉 ROA",    "roa",          "%",  0.01, 0.001),
        ("💵 Net Margin", "profit_margin","%" , 0.01, 0.001),
    ]
    cols_kpi = st.columns(6)
    for col, (label, field, unit, div, _) in zip(cols_kpi, kpi_defs):
        val = latest.get(field, np.nan)
        pval = prev.get(field, np.nan) if prev is not None else np.nan
        with col:
            if pd.isna(val):
                st.metric(label, "N/A")
            elif unit == "%":
                delta = f"{(val - pval) / 0.01:.1f}%" if not pd.isna(pval) else None
                st.metric(label, f"{val*100:.1f}%", delta)
            else:
                delta = f"{(val-pval)/pval*100:.1f}%" if not pd.isna(pval) and pval != 0 else None
                st.metric(label, fmt_b(val), delta)

    st.markdown("---")

    tab1, tab2, tab3, tab4 = st.tabs(["📦 Revenue & Profit", "📊 Financial Ratios", "🏛 Balance Sheet", "📈 Growth"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            fig.add_trace(go.Bar(x=cdf["fyear"], y=cdf["revt"] / 1e9, name="Revenue",
                                  marker_color="#3b82f6"), secondary_y=False)
            fig.add_trace(go.Bar(x=cdf["fyear"], y=cdf["ni"] / 1e9, name="Net Income",
                                  marker_color="#10b981"), secondary_y=False)
            fig.add_trace(go.Scatter(x=cdf["fyear"], y=cdf["profit_margin"] * 100,
                                      mode="lines+markers", name="Net Margin(%)",
                                      line=dict(color="#f59e0b", width=2)), secondary_y=True)
            fig.update_layout(title="Revenue & Net Income", height=340,
                              legend=dict(orientation="h", y=1.12), barmode="group")
            fig.update_yaxes(title_text="$B", secondary_y=False)
            fig.update_yaxes(title_text="Net Margin(%)", secondary_y=True)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(x=cdf["fyear"], y=cdf["oibdp"] / 1e9,
                                       fill="tozeroy", mode="lines+markers", name="EBITDA",
                                       line=dict(color="#8b5cf6", width=2.5),
                                       fillcolor="rgba(139,92,246,0.15)"))
            fig2.update_layout(title="EBITDA Trend", height=340, yaxis_title="$B")
            st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            f3 = go.Figure()
            for m, name, clr in [("roe", "ROE", "#3b82f6"), ("roa", "ROA", "#10b981")]:
                f3.add_trace(go.Scatter(x=cdf["fyear"], y=cdf[m] * 100,
                                        mode="lines+markers", name=name,
                                        line=dict(width=2.5, color=clr)))
            f3.update_layout(title="ROE & ROA", height=320, yaxis_title="%",
                             legend=dict(orientation="h", y=1.1))
            st.plotly_chart(f3, use_container_width=True)
        with c2:
            f4 = make_subplots(specs=[[{"secondary_y": True}]])
            f4.add_trace(go.Scatter(x=cdf["fyear"], y=cdf["debt_to_equity"],
                                     mode="lines+markers", name="Debt/Equity",
                                     line=dict(color="#ef4444", width=2.5)), secondary_y=False)
            f4.add_trace(go.Scatter(x=cdf["fyear"], y=cdf["current_ratio"],
                                     mode="lines+markers", name="Current Ratio",
                                     line=dict(color="#f59e0b", width=2.5)), secondary_y=True)
            f4.update_layout(title="Solvency Metrics", height=320,
                             legend=dict(orientation="h", y=1.1))
            f4.update_yaxes(title_text="Debt/Equity", secondary_y=False)
            f4.update_yaxes(title_text="Current Ratio", secondary_y=True)
            st.plotly_chart(f4, use_container_width=True)

    with tab3:
        bs = cdf[["fyear", "act", "at", "lct", "lt", "seq"]].dropna()
        c1, c2 = st.columns(2)
        with c1:
            fa = go.Figure()
            fa.add_trace(go.Bar(name="Current Assets", x=bs["fyear"],
                                 y=bs["act"] / 1e9, marker_color="#60a5fa"))
            fa.add_trace(go.Bar(name="Non-current Assets", x=bs["fyear"],
                                 y=(bs["at"] - bs["act"]) / 1e9, marker_color="#1d4ed8"))
            fa.update_layout(barmode="stack", title="Asset Structure", height=320,
                             yaxis_title="$B", legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fa, use_container_width=True)
        with c2:
            fl = go.Figure()
            fl.add_trace(go.Bar(name="Current Liabilities", x=bs["fyear"],
                                 y=bs["lct"] / 1e9, marker_color="#fca5a5"))
            fl.add_trace(go.Bar(name="Non-current Liabilities", x=bs["fyear"],
                                 y=(bs["lt"] - bs["lct"]).clip(lower=0) / 1e9,
                                 marker_color="#dc2626"))
            fl.add_trace(go.Bar(name="Shareholders Equity", x=bs["fyear"],
                                 y=bs["seq"] / 1e9, marker_color="#4ade80"))
            fl.update_layout(barmode="stack", title="Liabilities & Equity", height=320,
                             yaxis_title="$B", legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fl, use_container_width=True)

    with tab4:
        fg = go.Figure()
        if "revenue_growth" in cdf.columns:
            rg = cdf["revenue_growth"].fillna(0)
            fg.add_trace(go.Bar(x=cdf["fyear"], y=rg * 100,
                                 name="Revenue Growth(%)",
                                 marker_color=["#10b981" if v >= 0 else "#ef4444" for v in rg]))
        if "ni_growth" in cdf.columns:
            fg.add_trace(go.Scatter(x=cdf["fyear"], y=cdf["ni_growth"] * 100,
                                     mode="lines+markers", name="Net Income Growth(%)",
                                     line=dict(color="#f59e0b", width=2)))
        fg.add_hline(y=0, line_dash="dash", line_color="gray")
        fg.update_layout(title="Annual Growth Rates", height=360, yaxis_title="%",
                         legend=dict(orientation="h", y=1.1), barmode="group")
        st.plotly_chart(fg, use_container_width=True)

    # Compare mode
    if compare_on and sel2:
        st.markdown("---")
        st.markdown(f"### 📊 Comparison: {sel} vs {sel2}")
        cdf2 = df[df["conm"] == sel2].sort_values("fyear")
        if not cdf2.empty:
            l2 = cdf2.iloc[-1]
            metrics_cmp = ["roe", "roa", "profit_margin", "debt_to_equity",
                           "current_ratio", "asset_turnover"]
            labels_cmp = ["ROE", "ROA", "Net Margin", "Debt/Equity", "Current Ratio", "Asset Turnover"]
            v1 = [latest.get(m, np.nan) for m in metrics_cmp]
            v2 = [l2.get(m, np.nan) for m in metrics_cmp]
            fc = go.Figure()
            fc.add_trace(go.Bar(name=sel, x=labels_cmp, y=v1, marker_color="#3b82f6"))
            fc.add_trace(go.Bar(name=sel2, x=labels_cmp, y=v2, marker_color="#f59e0b"))
            fc.update_layout(barmode="group", height=360,
                             legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fc, use_container_width=True)

            c1, c2 = st.columns(2)
            for col_, comp_, comp_df_ in [(c1, sel, cdf), (c2, sel2, cdf2)]:
                with col_:
                    st.markdown(f"**{comp_} Revenue Trend**")
                    ft = px.area(comp_df_, x="fyear", y="revt",
                                  labels={"revt": "Revenue", "fyear": "Year"})
                    ft.update_layout(height=220)
                    st.plotly_chart(ft, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — Sector Comparison
# ══════════════════════════════════════════════════════════════════════════════
def page_sector():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">📊 Sector Comparison</div>
                <div class="brand-sub">11 GICS sectors · Rankings · Box plots · Trend lines</div>
            </div>
            <div class="brand-badge">Sector Comparison</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    METRIC_MAP = {
        "ROE": "roe", "ROA": "roa", "Net Margin": "profit_margin",
        "EBITDA Margin": "ebitda_margin", "Current Ratio": "current_ratio",
        "Debt/Equity": "debt_to_equity", "Asset Turnover": "asset_turnover",
    }
    METRIC_MAP = {k: v for k, v in METRIC_MAP.items() if v in df.columns}

    c1, c2, c3 = st.columns(3)
    with c1:
        sectors = sorted(df["sector_name"].dropna().unique().tolist())
        sel_sector = st.selectbox("Select Sector", sectors)
    with c2:
        sel_metric_lbl = st.selectbox("Metric", list(METRIC_MAP.keys()))
        sel_metric = METRIC_MAP[sel_metric_lbl]
    with c3:
        sel_yr = st.selectbox("Year", sorted(df["fyear"].unique().tolist(), reverse=True))

    sdf = df[(df["sector_name"] == sel_sector) & (df["fyear"] == sel_yr)]
    is_pct = sel_metric in ["roe", "roa", "profit_margin", "ebitda_margin"]
    mult = 100 if is_pct else 1

    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown(f'<p class="section-title">{sel_sector} — {sel_metric_lbl} Ranking ({sel_yr})</p>',
                    unsafe_allow_html=True)
        rdf = sdf[["conm", sel_metric]].dropna().sort_values(sel_metric).tail(30)
        clrs = ["#ef4444" if v < 0 else "#3b82f6" for v in rdf[sel_metric]]
        fb = go.Figure(go.Bar(
            x=rdf[sel_metric] * mult, y=rdf["conm"], orientation="h",
            marker_color=clrs,
            text=[f"{v*mult:.1f}{'%' if is_pct else 'x'}" for v in rdf[sel_metric]],
            textposition="outside",
        ))
        fb.update_layout(height=max(380, len(rdf) * 18),
                         xaxis_title=f"{sel_metric_lbl}({'%' if is_pct else 'x'})",
                         margin=dict(t=10, l=0, r=80))
        st.plotly_chart(fb, use_container_width=True)

    with col2:
        st.markdown('<p class="section-title">Sector Summary Stats</p>', unsafe_allow_html=True)
        stats = sdf[sel_metric].describe()
        sdata = {
            "Stat": ["Count", "Mean", "Median", "Min", "Max", "Std Dev"],
            "Value": [
                f"{int(stats['count'])}",
                f"{stats['mean']*mult:.2f}{'%' if is_pct else 'x'}",
                f"{stats['50%']*mult:.2f}{'%' if is_pct else 'x'}",
                f"{stats['min']*mult:.2f}{'%' if is_pct else 'x'}",
                f"{stats['max']*mult:.2f}{'%' if is_pct else 'x'}",
                f"{stats['std']*mult:.2f}{'%' if is_pct else 'x'}",
            ],
        }
        st.dataframe(pd.DataFrame(sdata), use_container_width=True, hide_index=True)

        all_yr = df[df["fyear"] == sel_yr][["sector_name", sel_metric]].dropna()
        fb2 = px.box(all_yr, x="sector_name", y=sel_metric, color="sector_name",
                     title=f"All Sectors — {sel_metric_lbl} Distribution",
                     color_discrete_sequence=COLORS)
        fb2.update_layout(height=330, showlegend=False, xaxis={"tickangle": 45})
        st.plotly_chart(fb2, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-title">Sector Trend Over Years (Median)</p>', unsafe_allow_html=True)
    trend = df.groupby(["fyear", "sector_name"])[sel_metric].median().reset_index()
    ft = px.line(trend, x="fyear", y=sel_metric, color="sector_name",
                  markers=True, color_discrete_sequence=COLORS,
                  title=f"Sector {sel_metric_lbl} — Annual Median",
                  labels={"fyear": "Year", sel_metric: sel_metric_lbl, "sector_name": "Sector"})
    ft.update_layout(height=400, legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(ft, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — Profitability Matrix
# ══════════════════════════════════════════════════════════════════════════════
def page_profitability():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">💹 Profitability Matrix</div>
                <div class="brand-sub">ROE/ROA bubble · Heatmap · DuPont · Top/Bottom ranking</div>
            </div>
            <div class="brand-badge">Profitability Matrix</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    sel_yr = st.selectbox("Select Year", sorted(df["fyear"].unique().tolist(), reverse=True))
    dfy = df[df["fyear"] == sel_yr].dropna(subset=["roe", "roa", "profit_margin", "revt"])
    dfy = dfy[dfy["roe"].between(-2, 2) & dfy["roa"].between(-1, 1)]

    t1, t2, t3, t4 = st.tabs(["Bubble Chart", "Heatmap", "DuPont Analysis", "Top/Bottom Ranking"])

    with t1:
        st.markdown('<p class="section-title">ROE vs ROA Bubble Chart (size = Revenue)</p>', unsafe_allow_html=True)
        bub = dfy.nlargest(200, "revt")
        fg = px.scatter(bub, x="roa", y="roe", size=bub["revt"].clip(lower=1e8),
                         color="sector_name", hover_name="conm",
                         size_max=50, color_discrete_sequence=COLORS,
                         labels={"roa": "ROA", "roe": "ROE", "sector_name": "Sector"},
                         title=f"ROE vs ROA — {sel_yr} (Top 200 by Revenue)")
        fg.add_hline(y=0, line_dash="dash", line_color="gray", line_width=1)
        fg.add_vline(x=0, line_dash="dash", line_color="gray", line_width=1)
        apply_layout(fg, height=540,
                     xaxis=dict(tickformat=".0%", gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                     yaxis=dict(tickformat=".0%", gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                     legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center",
                                 font=dict(size=11), bgcolor="rgba(255,255,255,0.9)",
                                 bordercolor="#e2e8f0", borderwidth=1))
        st.plotly_chart(fg, use_container_width=True)

    with t2:
        st.markdown('<p class="section-title">Sector × Year Profitability Heatmap</p>', unsafe_allow_html=True)
        HMMAP = {"ROE": "roe", "ROA": "roa", "Net Margin": "profit_margin", "EBITDA Margin": "ebitda_margin"}
        HMMAP = {k: v for k, v in HMMAP.items() if v in df.columns}
        hm_sel = st.selectbox("Metric", list(HMMAP.keys()))
        hm_col = HMMAP[hm_sel]
        hm_data = df.groupby(["sector_name", "fyear"])[hm_col].median().unstack(fill_value=np.nan)
        fhm = px.imshow(hm_data * 100, color_continuous_scale="RdYlGn",
                         color_continuous_midpoint=5, aspect="auto",
                         labels={"x": "Year", "y": "Sector", "color": f"{hm_sel}(%)"},
                         title=f"Sector {hm_sel} Heatmap (Median %)")
        fhm.update_layout(height=450)
        st.plotly_chart(fhm, use_container_width=True)

    with t3:
        st.markdown('<p class="section-title">DuPont Decomposition — ROE = Net Margin × Asset Turnover × Leverage</p>',
                    unsafe_allow_html=True)
        companies = sorted(df["conm"].dropna().unique().tolist())
        dp_co = st.selectbox("Select Company", companies, key="dp")
        dc = df[df["conm"] == dp_co].sort_values("fyear").copy()
        dc = dc.dropna(subset=["profit_margin", "asset_turnover", "at", "seq"])
        dc["leverage"] = (dc["at"] / dc["seq"].replace(0, np.nan)).clip(upper=20)
        dc["roe_dp"] = dc["profit_margin"] * dc["asset_turnover"] * dc["leverage"]
        if dc.empty:
            st.warning("No DuPont data available for this company.")
        else:
            fdp = go.Figure()
            fdp.add_trace(go.Bar(x=dc["fyear"], y=dc["profit_margin"] * 100,
                                  name="Net Margin(%)", marker_color="#3b82f6"))
            fdp.add_trace(go.Bar(x=dc["fyear"], y=dc["asset_turnover"],
                                  name="Asset Turnover(x)", marker_color="#10b981"))
            fdp.add_trace(go.Bar(x=dc["fyear"], y=dc["leverage"],
                                  name="Leverage(x)", marker_color="#f59e0b"))
            fdp.add_trace(go.Scatter(x=dc["fyear"], y=dc["roe_dp"] * 100,
                                      mode="lines+markers", name="ROE(DuPont)%",
                                      line=dict(color="#ef4444", width=3)))
            fdp.update_layout(barmode="group", height=400, yaxis_title="Value",
                               legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fdp, use_container_width=True)

    with t4:
        RANK_MAP = {"Net Margin": "profit_margin", "ROE": "roe", "ROA": "roa", "EBITDA Margin": "ebitda_margin"}
        RANK_MAP = {k: v for k, v in RANK_MAP.items() if v in dfy.columns}
        rk_sel = st.selectbox("Rank By", list(RANK_MAP.keys()), key="rank_metric")
        rk_col = RANK_MAP[rk_sel]
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 🏆 Top 15")
            top15 = dfy.nlargest(15, rk_col)[["conm", "sector_name", rk_col]].copy()
            top15[rk_col] = (top15[rk_col] * 100).round(2)
            top15.columns = ["Company", "Sector", f"{rk_sel}(%)"]
            st.dataframe(top15, use_container_width=True, hide_index=True)
        with c2:
            st.markdown("#### ⚠️ Bottom 15")
            bot15 = dfy.nsmallest(15, rk_col)[["conm", "sector_name", rk_col]].copy()
            bot15[rk_col] = (bot15[rk_col] * 100).round(2)
            bot15.columns = ["Company", "Sector", f"{rk_sel}(%)"]
            st.dataframe(bot15, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — Solvency & Liquidity
# ══════════════════════════════════════════════════════════════════════════════
def page_solvency():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">🏦 Solvency & Liquidity</div>
                <div class="brand-sub">Current ratio · Debt/equity · Leverage scatter · Trend lines</div>
            </div>
            <div class="brand-badge">Solvency & Liquidity</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    sel_yr = st.selectbox("Select Year", sorted(df["fyear"].unique().tolist(), reverse=True))
    dfy = df[df["fyear"] == sel_yr].copy()

    t1, t2, t3 = st.tabs(["Liquidity", "Leverage", "Trend"])

    with t1:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<p class="section-title">Current Ratio Distribution</p>', unsafe_allow_html=True)
            cr = dfy["current_ratio"].dropna().clip(0, 10)
            fh = px.histogram(cr, nbins=60, color_discrete_sequence=["#3b82f6"],
                               labels={"value": "Current Ratio", "count": "Companies"},
                               title="Current Ratio Distribution")
            fh.add_vline(x=1.0, line_dash="dash", line_color="red",
                          annotation_text="Warning 1.0")
            fh.add_vline(x=2.0, line_dash="dash", line_color="green",
                          annotation_text="Healthy 2.0")
            fh.update_layout(height=360)
            st.plotly_chart(fh, use_container_width=True)
        with c2:
            st.markdown('<p class="section-title">Median Current Ratio by Sector</p>', unsafe_allow_html=True)
            scr = dfy.groupby("sector_name")["current_ratio"].median().sort_values()
            clrs = ["#10b981" if v >= 1.5 else "#ef4444" for v in scr.values]
            fb = go.Figure(go.Bar(x=scr.values, y=scr.index, orientation="h",
                                   marker_color=clrs,
                                   text=[f"{v:.2f}x" for v in scr.values],
                                   textposition="outside"))
            fb.add_vline(x=1.5, line_dash="dash", line_color="orange",
                          annotation_text="Warning 1.5x")
            fb.update_layout(height=360, xaxis_title="Current Ratio (Median)")
            st.plotly_chart(fb, use_container_width=True)

    with t2:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<p class="section-title">Debt/Equity Distribution</p>', unsafe_allow_html=True)
            de = dfy["debt_to_equity"].dropna().clip(-1, 10)
            fde = px.histogram(de, nbins=60, color_discrete_sequence=["#ef4444"],
                                labels={"value": "Debt/Equity", "count": "Companies"},
                                title="Debt/Equity Distribution")
            fde.add_vline(x=2.0, line_dash="dash", line_color="orange",
                           annotation_text="High Leverage Warning 2.0x")
            fde.update_layout(height=360)
            st.plotly_chart(fde, use_container_width=True)
        with c2:
            st.markdown('<p class="section-title">Leverage vs Profitability</p>', unsafe_allow_html=True)
            sc = dfy[["conm", "sector_name", "debt_to_equity", "roe"]].dropna()
            sc = sc[sc["debt_to_equity"].between(0, 8) & sc["roe"].between(-0.5, 1)]
            fsc = px.scatter(sc, x="debt_to_equity", y="roe",
                              color="sector_name", hover_name="conm",
                              color_discrete_sequence=COLORS,
                              labels={"debt_to_equity": "Debt/Equity", "roe": "ROE",
                                      "sector_name": "Sector"},
                              title="Debt/Equity vs ROE")
            fsc.update_layout(height=360, yaxis_tickformat=".0%")
            st.plotly_chart(fsc, use_container_width=True)

    with t3:
        tdata = df.groupby(["fyear", "sector_name"]).agg(
            de_med=("debt_to_equity", "median"),
            cr_med=("current_ratio", "median"),
        ).reset_index()
        c1, c2 = st.columns(2)
        with c1:
            ft1 = px.line(tdata, x="fyear", y="de_med", color="sector_name",
                           markers=True, color_discrete_sequence=COLORS,
                           title="Debt/Equity Trend by Sector",
                           labels={"fyear": "Year", "de_med": "Debt/Equity (Median)"})
            ft1.update_layout(height=400, legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(ft1, use_container_width=True)
        with c2:
            ft2 = px.line(tdata, x="fyear", y="cr_med", color="sector_name",
                           markers=True, color_discrete_sequence=COLORS,
                           title="Current Ratio Trend by Sector",
                           labels={"fyear": "Year", "cr_med": "Current Ratio (Median)"})
            ft2.add_hline(y=1.5, line_dash="dash", line_color="red",
                           annotation_text="Warning")
            ft2.update_layout(height=400, legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(ft2, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 6 — Growth Trends
# ══════════════════════════════════════════════════════════════════════════════
def page_growth():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">📈 Growth Trends</div>
                <div class="brand-sub">CAGR calculator · Growth distribution · Growth×Profit quadrant</div>
            </div>
            <div class="brand-badge">Growth Trends</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    t1, t2, t3 = st.tabs(["Sector Growth", "Growth Distribution", "Growth vs Profit Quadrant"])

    with t1:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<p class="section-title">Revenue Growth Trend by Sector</p>', unsafe_allow_html=True)
            if "revenue_growth" in df.columns:
                rg = df.groupby(["fyear", "sector_name"])["revenue_growth"].median().reset_index()
                # Clip outliers to -30%~+30% for display
                rg["revenue_growth"] = rg["revenue_growth"].clip(-0.30, 0.30)
                fg = px.line(rg, x="fyear", y="revenue_growth", color="sector_name",
                              markers=True, color_discrete_sequence=COLORS,
                              labels={"fyear": "Year", "revenue_growth": "Revenue Growth",
                                      "sector_name": "Sector"},
                              title="Median Revenue Growth by Sector")
                fg.add_hline(y=0, line_dash="dash", line_color="#94a3b8", line_width=1.5)
                apply_layout(fg, height=420,
                             yaxis=dict(tickformat=".0%", range=[-0.35, 0.35],
                                        gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                             xaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                             legend=dict(orientation="h", y=-0.25, font=dict(size=11)))
                st.plotly_chart(fg, use_container_width=True)
            else:
                st.info("Column `revenue_growth` not found in dataset.")

        with c2:
            st.markdown('<p class="section-title">CAGR Calculator</p>', unsafe_allow_html=True)
            companies = sorted(df["conm"].dropna().unique().tolist())
            cagr_co = st.selectbox("Select Company", companies, key="cagr")
            cd = df[df["conm"] == cagr_co][["fyear", "revt", "ni"]].sort_values("fyear").dropna()
            if len(cd) >= 2:
                sy, ey = int(cd["fyear"].min()), int(cd["fyear"].max())
                n = ey - sy
                rs = cd[cd["fyear"] == sy]["revt"].values[0]
                re_ = cd[cd["fyear"] == ey]["revt"].values[0]
                rcagr = (re_ / rs) ** (1 / n) - 1 if rs > 0 else np.nan
                ni_s = cd[cd["fyear"] == sy]["ni"].values[0]
                ni_e = cd[cd["fyear"] == ey]["ni"].values[0]
                ncagr = (ni_e / ni_s) ** (1 / n) - 1 if ni_s > 0 and ni_e > 0 else np.nan
                m1, m2 = st.columns(2)
                m1.metric(f"Revenue CAGR ({sy}–{ey})", f"{rcagr*100:.1f}%" if not pd.isna(rcagr) else "N/A")
                m2.metric(f"Net Income CAGR ({sy}–{ey})", f"{ncagr*100:.1f}%" if not pd.isna(ncagr) else "N/A")
                fc = px.bar(cd, x="fyear", y="revt",
                             labels={"revt": "Revenue", "fyear": "Year"},
                             title=f"{cagr_co} Revenue History",
                             color_discrete_sequence=["#3b82f6"])
                fc.update_layout(height=280)
                st.plotly_chart(fc, use_container_width=True)

    with t2:
        sel_yr2 = st.selectbox("Year", sorted(df["fyear"].unique().tolist(), reverse=True), key="gy2")
        if "revenue_growth" in df.columns:
            gd = df[df["fyear"] == sel_yr2]["revenue_growth"].dropna().clip(-1, 2)
            c1, c2 = st.columns(2)
            with c1:
                fhg = px.histogram(gd * 100, nbins=60, color_discrete_sequence=["#3b82f6"],
                                    labels={"value": "Revenue Growth (%)", "count": "Companies"},
                                    title=f"Revenue Growth Distribution — {sel_yr2}")
                fhg.add_vline(x=0, line_dash="dash", line_color="red")
                fhg.update_layout(height=380)
                st.plotly_chart(fhg, use_container_width=True)
            with c2:
                sg = df[df["fyear"] == sel_yr2].groupby("sector_name")["revenue_growth"].median().reset_index()
                sg.columns = ["sector_name", "med_growth"]
                # Clip extreme values to -30%~+30% for display
                sg["med_growth_clipped"] = sg["med_growth"].clip(-0.30, 0.30)
                sg = sg.sort_values("med_growth_clipped")
                fsg = go.Figure(go.Bar(
                    x=sg["med_growth_clipped"] * 100,
                    y=sg["sector_name"],
                    orientation="h",
                    marker_color=["#10b981" if v >= 0 else "#ef4444" for v in sg["med_growth_clipped"]],
                    text=[f"{v*100:.1f}%" for v in sg["med_growth"]],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Median Growth: %{text}<extra></extra>",
                ))
                apply_layout(fsg, title=f"Median Revenue Growth by Sector — {sel_yr2}", height=380,
                             xaxis=dict(title="Median Revenue Growth (%)", range=[-35, 35],
                                        gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                             yaxis=dict(gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                             margin=dict(t=48, b=36, l=12, r=80))
                st.plotly_chart(fsg, use_container_width=True)
        else:
            st.info("Column `revenue_growth` not found in dataset.")

    with t3:
        sel_yr3 = st.selectbox("Year", sorted(df["fyear"].unique().tolist(), reverse=True), key="gy3")
        if "revenue_growth" in df.columns:
            gp = df[df["fyear"] == sel_yr3][
                ["conm", "sector_name", "revenue_growth", "profit_margin", "revt"]
            ].dropna()
            gp = gp[gp["revenue_growth"].between(-1, 3) & gp["profit_margin"].between(-0.5, 0.5)]
            fgp = px.scatter(gp, x="revenue_growth", y="profit_margin",
                              color="sector_name", size=gp["revt"].clip(lower=1e8),
                              hover_name="conm", color_discrete_sequence=COLORS, size_max=40,
                              labels={"revenue_growth": "Revenue Growth", "profit_margin": "Net Margin",
                                      "sector_name": "Sector"},
                              title=f"Growth vs Profitability Quadrant — {sel_yr3}")
            fgp.add_hline(y=0, line_dash="dash", line_color="gray")
            fgp.add_vline(x=0, line_dash="dash", line_color="gray")
            fgp.add_annotation(x=1.0, y=0.25, text="⭐ High Growth High Profit",
                                showarrow=False, font=dict(color="#16a34a", size=12))
            fgp.add_annotation(x=-0.5, y=0.25, text="💰 Low Growth High Profit",
                                showarrow=False, font=dict(color="#1d4ed8", size=12))
            fgp.add_annotation(x=1.0, y=-0.15, text="🚀 High Growth Low Profit",
                                showarrow=False, font=dict(color="#d97706", size=12))
            fgp.add_annotation(x=-0.5, y=-0.15, text="⚠️ Low Growth Low Profit",
                                showarrow=False, font=dict(color="#dc2626", size=12))
            apply_layout(fgp, height=560,
                         xaxis=dict(tickformat=".0%", gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                         yaxis=dict(tickformat=".0%", gridcolor="#f1f5f9", linecolor="#e2e8f0"),
                         legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center",
                                     font=dict(size=11), bgcolor="rgba(255,255,255,0.9)",
                                     bordercolor="#e2e8f0", borderwidth=1))
            st.plotly_chart(fgp, use_container_width=True)
        else:
            st.info("Column `revenue_growth` not found in dataset.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 7 — Financial Health Score
# ══════════════════════════════════════════════════════════════════════════════
def _calc_z(r):
    """Compute Altman Z-Score from a data row."""
    try:
        ta = r["at"]
        if ta <= 0 or pd.isna(ta):
            return np.nan
        wc = r["act"] - r["lct"]
        re_ = r.get("re", r["seq"] * 0.5) if not pd.isna(r.get("re", np.nan)) else r["seq"] * 0.5
        ebit = r.get("oibdp", r.get("ni", 0) * 1.2)
        if pd.isna(ebit):
            ebit = 0
        mve = r.get("market_cap", r["seq"])
        if pd.isna(mve) or mve <= 0:
            mve = r["seq"]
        tl = r["lt"]
        x1 = wc / ta
        x2 = re_ / ta
        x3 = ebit / ta
        x4 = mve / tl if tl and tl > 0 else 0
        x5 = r["revt"] / ta
        return 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 1.0 * x5
    except Exception:
        return np.nan


def page_health():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">🎯 Financial Health Score</div>
                <div class="brand-sub">Altman Z-Score bankruptcy risk · 6-axis radar · Health history</div>
            </div>
            <div class="brand-badge">Financial Health Score</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    c1, c2 = st.columns([3, 1])
    with c1:
        companies = sorted(df["conm"].dropna().unique().tolist())
        hco = st.selectbox("Select Company", companies, key="hco")
    with c2:
        hyr = st.selectbox("Year", sorted(df["fyear"].unique().tolist(), reverse=True), key="hyr")

    row_df = df[(df["conm"] == hco) & (df["fyear"] == hyr)]
    co_all = df[df["conm"] == hco].sort_values("fyear")

    if row_df.empty:
        st.warning("No data available for this company in the selected year.")
        return

    r = row_df.iloc[0]
    required = ["act", "lct", "at", "lt", "revt", "seq"]
    if any(pd.isna(r.get(c)) for c in required):
        st.warning("Key financial data incomplete for this year; Z-Score cannot be calculated.")
        return

    z = _calc_z(r)

    if z is None or pd.isna(z):
        st.warning("Z-Score calculation failed. Please check data completeness.")
        return

    if z > 2.99:
        zone, zclr, zdesc = "Safe Zone 🟢", "#10b981", "Financially healthy, low bankruptcy risk"
    elif z > 1.81:
        zone, zclr, zdesc = "Grey Zone 🟡", "#f59e0b", "Moderate health, monitor closely"
    else:
        zone, zclr, zdesc = "Distress Zone 🔴", "#ef4444", "Financial stress, elevated bankruptcy risk"

    col1, col2, col3 = st.columns([1, 2, 2])

    with col1:
        st.markdown(
            f"""<div style='background:{zclr}18;border:2px solid {zclr};
                border-radius:14px;padding:1.4rem;text-align:center;'>
            <div style='font-size:2.8rem;font-weight:900;color:{zclr};'>{z:.2f}</div>
            <div style='font-size:1rem;font-weight:700;color:{zclr};margin-top:4px;'>{zone}</div>
            <div style='font-size:0.8rem;color:#64748b;margin-top:6px;'>{zdesc}</div>
            </div>""",
            unsafe_allow_html=True,
        )
        st.markdown("#### Z-Score Factor Detail")
        ta = r["at"]
        wc = r["act"] - r["lct"]
        re_ = r.get("re", r["seq"] * 0.5)
        if pd.isna(re_):
            re_ = r["seq"] * 0.5
        ebit = r.get("oibdp", r.get("ni", 0) * 1.2)
        if pd.isna(ebit):
            ebit = 0
        mve = r.get("market_cap", r["seq"])
        if pd.isna(mve) or mve <= 0:
            mve = r["seq"]
        x1, x2, x3 = wc / ta, re_ / ta, ebit / ta
        x4 = mve / r["lt"] if r["lt"] > 0 else 0
        x5 = r["revt"] / ta
        comp_df = pd.DataFrame({
            "Factor": ["X1 WorkCap/Assets", "X2 RetEarnings/Assets", "X3 EBIT/Assets",
                       "X4 Equity/Liab", "X5 Sales/Assets"],
            "Raw Value": [f"{v:.3f}" for v in [x1, x2, x3, x4, x5]],
            "Weight": ["×1.2", "×1.4", "×3.3", "×0.6", "×1.0"],
            "Contribution": [f"{v:.3f}" for v in [1.2*x1, 1.4*x2, 3.3*x3, 0.6*x4, 1.0*x5]],
        })
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

    with col2:
        fg = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=min(max(z, -2), 6),
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": "Altman Z-Score", "font": {"size": 15}},
            delta={"reference": 2.99, "increasing": {"color": "#10b981"},
                   "decreasing": {"color": "#ef4444"}},
            gauge={
                "axis": {"range": [-2, 6], "tickwidth": 1},
                "bar": {"color": zclr, "thickness": 0.28},
                "steps": [
                    {"range": [-2, 1.81], "color": "#fee2e2"},
                    {"range": [1.81, 2.99], "color": "#fef3c7"},
                    {"range": [2.99, 6], "color": "#d1fae5"},
                ],
                "threshold": {"line": {"color": "black", "width": 2},
                               "thickness": 0.75, "value": 2.99},
            },
        ))
        fg.update_layout(height=320, margin=dict(t=50, b=10))
        st.plotly_chart(fg, use_container_width=True)

        # Industry average comparison
        sector_name = r.get("sector_name", None)
        if sector_name:
            same = df[(df["sector_name"] == sector_name) & (df["fyear"] == hyr)]
            same_z = same.apply(_calc_z, axis=1).dropna()
            if len(same_z) > 0:
                pct = (same_z < z).mean() * 100
                st.info(
                    f"📌 {hco} Z-Score **{z:.2f}** ranks above **{pct:.0f}%** of peers"
                    f"(Sector median: {same_z.median():.2f})"
                )

    with col3:
        roe_v = r.get("roe", 0) or 0
        cr_v = r.get("current_ratio", 0) or 0
        at_v = r.get("asset_turnover", 0) or 0
        rg_v = r.get("revenue_growth", 0) or 0
        de_v = r.get("debt_to_equity", 0) or 0
        pm_v = r.get("profit_margin", 0) or 0

        scores = {
            "Profitability": min(max((roe_v + 0.2) / 0.6, 0), 1) * 100,
            "Liquidity": min(max(cr_v / 3, 0), 1) * 100,
            "Asset Efficiency": min(max(at_v / 1.5, 0), 1) * 100,
            "Growth": min(max((rg_v + 0.2) / 0.6, 0), 1) * 100,
            "Low Leverage": min(max(1 - de_v / 5, 0), 1) * 100,
            "Net Margin": min(max((pm_v + 0.1) / 0.5, 0), 1) * 100,
        }
        cats = list(scores.keys())
        vals = list(scores.values())
        fr = go.Figure(go.Scatterpolar(
            r=vals + [vals[0]], theta=cats + [cats[0]],
            fill="toself",
            fillcolor=f"rgba({int(zclr[1:3],16)},{int(zclr[3:5],16)},{int(zclr[5:7],16)},0.25)",
            line=dict(color=zclr, width=2.5),
        ))
        fr.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            title="Financial Health Radar", height=320, margin=dict(t=50, b=20),
        )
        st.plotly_chart(fr, use_container_width=True)



# ══════════════════════════════════════════════════════════════════════════════
# PAGE 8 — Data Explorer
# ══════════════════════════════════════════════════════════════════════════════
def page_explorer():
    st.markdown(
        """<div class="brand-banner">
            <div>
                <div class="brand-title">🔎 Data Explorer</div>
                <div class="brand-sub">Multi-filter · Data table · CSV export · Custom chart builder</div>
            </div>
            <div class="brand-badge">Data Explorer</div>
        </div>""",
        unsafe_allow_html=True,
    )
    if df is None and no_data():
        return

    t1, t2 = st.tabs(["Filter & Export", "Custom Chart Builder"])

    with t1:
        c1, c2, c3 = st.columns(3)
        with c1:
            sf = st.multiselect("Sector", sorted(df["sector_name"].dropna().unique()), key="ef1")
        with c2:
            yf = st.multiselect("Year", sorted(df["fyear"].unique(), reverse=True), key="ef2")
        with c3:
            min_rev = st.number_input("Min Revenue ($B)", min_value=0.0, value=0.0, step=0.5)

        filt = df.copy()
        if sf:
            filt = filt[filt["sector_name"].isin(sf)]
        if yf:
            filt = filt[filt["fyear"].isin(yf)]
        if min_rev > 0:
            filt = filt[filt["revt"] >= min_rev * 1e9]

        st.markdown(f"**Filtered: {len(filt):,} rows · {filt['conm'].nunique():,} companies**")

        DISP = {
            "conm": "Company", "tic": "Ticker", "fyear": "FY", "sector_name": "Sector",
            "revt": "Revenue($B)", "ni": "Net Inc($B)", "at": "Total Assets($B)",
            "roe": "ROE(%)", "roa": "ROA(%)", "profit_margin": "Net Margin(%)",
            "current_ratio": "Curr. Ratio", "debt_to_equity": "Debt/Equity",
        }
        show_cols = [c for c in DISP if c in filt.columns]
        disp = filt[show_cols].copy()
        for c in ["revt", "ni", "at"]:
            if c in disp.columns:
                disp[c] = (disp[c] / 1e9).round(3)
        for c in ["roe", "roa", "profit_margin"]:
            if c in disp.columns:
                disp[c] = (disp[c] * 100).round(2)
        disp.columns = [DISP.get(c, c) for c in disp.columns]

        st.dataframe(disp, use_container_width=True, height=420)
        st.download_button(
            "📥 Download Filtered Data (CSV)",
            data=filt.to_csv(index=False).encode("utf-8"),
            file_name="financial_data_filtered.csv",
            mime="text/csv",
        )

    with t2:
        NUM_COLS = {
            "revt": "Revenue", "ni": "Net Income", "at": "Total Assets",
            "roe": "ROE", "roa": "ROA", "profit_margin": "Net Margin",
            "ebitda_margin": "EBITDA Margin", "current_ratio": "Current Ratio",
            "debt_to_equity": "Debt/Equity", "asset_turnover": "Asset Turnover",
            "revenue_growth": "Revenue Growth",
        }
        avail = {k: v for k, v in NUM_COLS.items() if k in df.columns}

        cc1, cc2, cc3, cc4 = st.columns(4)
        with cc1:
            xc = st.selectbox("X Axis", list(avail.keys()),
                               format_func=lambda x: avail[x])
        with cc2:
            yc = st.selectbox("Y Axis", list(avail.keys()), index=1,
                               format_func=lambda x: avail[x])
        with cc3:
            chart_t = st.selectbox("Chart Type", ["Scatter", "Line by Year", "Bar by Sector"])
        with cc4:
            cyr = st.selectbox("Year", sorted(df["fyear"].unique().tolist(), reverse=True), key="cyr")

        # Deduplicate columns to prevent DuplicateError
        base_cols = [xc, yc, "sector_name", "conm", "revt"]
        unique_cols = list(dict.fromkeys(base_cols))   # preserve order, drop dups
        cdf_ = df[df["fyear"] == cyr][unique_cols].dropna(subset=[xc, yc])
        # Fallback for bubble size column
        if "revt" not in cdf_.columns:
            cdf_ = cdf_.copy()
            cdf_["revt"] = df.loc[cdf_.index, "revt"].fillna(1e9)

        if chart_t == "Scatter":
            # Bubble size: use abs(revt) in case revt is also an axis
            bubble_size = cdf_["revt"].abs().clip(lower=1e8)
            fc = px.scatter(cdf_, x=xc, y=yc, color="sector_name",
                             hover_name="conm", size=bubble_size,
                             size_max=40, color_discrete_sequence=COLORS,
                             labels={xc: avail[xc], yc: avail[yc], "sector_name": "Sector"},
                             title=f"{avail[xc]} vs {avail[yc]} ({cyr})")
        elif chart_t == "Line by Year":
            line_df = df.groupby(["fyear", "sector_name"])[[yc]].median().reset_index()
            fc = px.line(line_df, x="fyear", y=yc, color="sector_name",
                          markers=True, color_discrete_sequence=COLORS,
                          labels={"fyear": "Year", yc: avail[yc]},
                          title=f"Sector {avail[yc]} — Annual Median")
        else:
            bar_df = cdf_.groupby("sector_name")[yc].median().reset_index().sort_values(yc)
            fc = px.bar(bar_df, x="sector_name", y=yc,
                         color=yc, color_continuous_scale="Blues",
                         labels={"sector_name": "Sector", yc: avail[yc]},
                         title=f"Sector {avail[yc]} Median ({cyr})")

        apply_layout(fc, height=560,
                     legend=dict(
                         orientation="h", y=-0.18, x=0.5, xanchor="center",
                         font=dict(size=11), bgcolor="rgba(255,255,255,0.9)",
                         bordercolor="#e2e8f0", borderwidth=1,
                     ),
                     margin=dict(t=48, b=80, l=12, r=12))
        st.plotly_chart(fc, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
PAGES = {
    "🏠  Market Overview": page_market,
    "🔍  Company Analysis": page_company,
    "📊  Sector Comparison": page_sector,
    "💹  Profitability": page_profitability,
    "🏦  Solvency & Liquidity": page_solvency,
    "📈  Growth Trends": page_growth,
    "🎯  Health Score": page_health,
    "🔎  Data Explorer": page_explorer,
}

PAGES[page]()

