
# dashboard/pages/lower_level.py
# pip install pydeck
# pip install pyproj
import pydeck as pdk
from pyproj import Transformer
import os
from turtle import color
from turtle import color
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.data import load_lower_level

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── Palette ────────────────────────────────────────────────────────────────
C_BG      = "#0b1120"
C_CARD    = "#131c2b"
C_BORDER  = "#22324a"

# Softer accent colors
C_ACCENT  = "#14b8a6"
C_YELLOW  = "#eab308"

C_TEXT    = "#f1f5f9"
C_MUTED   = "#94a3b8"

C_RED     = "#ef4444"
C_ORANGE  = "#f97316"

ENERGY_CLASS_COLORS = {
    "A+++": "#059669", "A++": "#059669", "A+": "#10b981", "A": "#34d399",
    "B": "#6ee7b7", "C": "#f6c90e", "D": "#f97316",
    "E": "#ef4444",  "F": "#dc2626",  "G": "#991b1b",
}
ENERGY_CLASS_ORDER = ["A+++", "A++", "A+", "A", "B", "C", "D", "E", "F", "G"]

STYLE = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@600;700;800&display=swap');

/* ───────────────── GLOBAL ───────────────── */

html, body, [class*="css"] {{
    font-family: 'DM Mono', monospace;
    background-color: {C_BG};
    color: {C_TEXT};
}}

.stApp {{
    background-color: #0b1120;
    color: #f1f5f9;
}}

.block-container {{
    padding: 1.5rem 2rem 2rem;
    background-color: #0b1120;
}}

/* ALL TEXT */
h1, h2, h3, h4, h5, h6, p, span, label, div {{
    color: #f1f5f9;
}}

/* ───────────────── SIDEBAR ───────────────── */

section[data-testid="stSidebar"] {{
    background-color: #131c2b;
    border-right: 1px solid #22324a;
}}

/* ───────────────── SELECTBOX ───────────────── */

.stSelectbox div[data-baseweb="select"] {{
    background-color: #131c2b !important;
    color: #f1f5f9 !important;
    border: 1px solid #22324a !important;
    border-radius: 8px !important;
}}

.stSelectbox * {{
    color: #f1f5f9 !important;
}}

div[data-baseweb="select"] > div {{
    background-color: #131c2b !important;
}}

/* DROPDOWN */
div[role="listbox"] {{
    background-color: #131c2b !important;
    color: #f1f5f9 !important;
    border: 1px solid #22324a !important;
}}

div[role="option"] {{
    background-color: #131c2b !important;
    color: #f1f5f9 !important;
}}

div[role="option"]:hover {{
    background-color: #1b2940 !important;
}}

/* ───────────────── EXPANDER ───────────────── */

.streamlit-expanderHeader {{
    background-color: #131c2b !important;
    color: #f1f5f9 !important;
    border-radius: 8px;
    border: 1px solid #22324a;
}}

/* ───────────────── DATAFRAME ───────────────── */

[data-testid="stDataFrame"] {{
    background-color: #131c2b !important;
    border: 1px solid #22324a !important;
    border-radius: 10px !important;
    overflow: hidden;
}}

[data-testid="stDataFrame"] div {{
    color: #f1f5f9 !important;
    background-color: #131c2b !important;
}}

[data-testid="stDataFrame"] table {{
    background-color: #131c2b !important;
}}

[data-testid="stDataFrame"] th {{
    background-color: #1b2940 !important;
    color: #f8fafc !important;
}}

[data-testid="stDataFrame"] td {{
    background-color: #131c2b !important;
    color: #f1f5f9 !important;
}}

/* ───────────────── PLOTLY ───────────────── */

/* Chart titles */
.js-plotly-plot .gtitle {{
    fill: #f1f5f9 !important;
}}

/* Axis labels */
.js-plotly-plot .xtick text,
.js-plotly-plot .ytick text {{
    fill: #f1f5f9 !important;
}}

/* Legend text */
.js-plotly-plot .legendtext {{
    fill: #f1f5f9 !important;
}}

/* General chart text */
.js-plotly-plot text {{
    fill: #f1f5f9 !important;
}}

/* Hover labels */
.plotly .hovertext {{
    fill: #ffffff !important;
}}

/* ───────────────── ADDRESS BANNER ───────────────── */

.addr-banner {{
    background: rgba(19, 28, 43, 0.75);
    backdrop-filter: blur(10px);
    border: 1px solid {C_BORDER};
    border-left: 4px solid {C_ACCENT};
    border-radius: 10px;
    padding: 14px 20px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 16px;
}}

.addr-text {{
    font-family:'Syne',sans-serif;
    font-size:18px;
    font-weight:700;
    color:{C_TEXT};
}}

.addr-sub {{
    font-size:11px;
    color:{C_MUTED};
    margin-top:3px;
}}

/* ───────────────── ENERGY BADGE ───────────────── */

.ec-badge {{
    font-family:'Syne',sans-serif;
    font-size:26px;
    font-weight:800;
    width:54px;
    height:54px;
    display:flex;
    align-items:center;
    justify-content:center;
    border-radius:8px;
    flex-shrink:0;
}}

/* ───────────────── KPI CARDS ───────────────── */

.kpi-row {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 20px;
}}

.kpi-card {{
    background: rgba(19, 28, 43, 0.75);
    backdrop-filter: blur(10px);
    border: 1px solid {C_BORDER};
    border-radius: 10px;
    padding: 16px 18px 13px;
    position: relative;
    overflow: hidden;
}}

.kpi-card .top-bar {{
    position:absolute;
    top:0;
    left:0;
    right:0;
    height:3px;
}}

.kpi-label {{
    font-size: 9px;
    letter-spacing:.13em;
    text-transform:uppercase;
    color: {C_MUTED};
    margin-bottom:7px;
}}

.kpi-value {{
    font-family:'Syne',sans-serif;
    font-size:24px;
    font-weight:700;
    color:{C_TEXT};
    line-height:1;
}}

.kpi-unit {{
    font-size:10px;
    color:{C_MUTED};
    margin-top:5px;
}}

/* ───────────────── PROGRESS BAR ───────────────── */

.prog-wrap {{
    background: rgba(19, 28, 43, 0.75);
    backdrop-filter: blur(10px);
    border:1px solid {C_BORDER};
    border-radius:10px;
    padding:15px 20px;
    margin-bottom:20px;
}}

.prog-label {{
    font-size:9px;
    letter-spacing:.12em;
    text-transform:uppercase;
    color:{C_MUTED};
    margin-bottom:9px;
}}

.prog-track {{
    background:{C_BORDER};
    border-radius:99px;
    height:8px;
    overflow:hidden;
}}

.prog-fill {{
    height:100%;
    border-radius:99px;
    background: linear-gradient(90deg, {C_ACCENT}, {C_YELLOW});
}}

.prog-meta {{
    display:flex;
    justify-content:space-between;
    font-size:10px;
    color:{C_MUTED};
    margin-top:6px;
}}

/* ───────────────── SECTION TITLES ───────────────── */

.sec-title {{
    font-family:'Syne',sans-serif;
    font-size:10px;
    letter-spacing:.16em;
    text-transform:uppercase;
    color:{C_ACCENT};
    border-left:3px solid {C_ACCENT};
    padding-left:10px;
    margin: 22px 0 12px;
}}

/* ───────────────── PLACEHOLDER ───────────────── */

.placeholder {{
    background:{C_CARD};
    border:1px dashed {C_BORDER};
    border-radius:10px;
    padding:70px 20px;
    text-align:center;
    color:{C_MUTED};
    font-size:13px;
    margin-top:16px;
}}

</style>
"""
CHART_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Mono, monospace", color=C_TEXT, size=11),
    margin=dict(l=10, r=10, t=40, b=10),
)
def apply_dark_chart(fig):

    fig.update_layout(
        paper_bgcolor=C_CARD,
        plot_bgcolor=C_CARD,

        font=dict(
            family="DM Mono, monospace",
            color=C_TEXT,
            size=11
        ),

        title_font=dict(
            color=C_TEXT,
            size=14
        ),

        hoverlabel=dict(
            bgcolor=C_CARD,
            font_size=12,
            font_color=C_TEXT,
            bordercolor=C_BORDER
        ),

        legend=dict(
            font=dict(color=C_TEXT)
        )
    )

    fig.update_xaxes(
        color=C_TEXT,
        gridcolor=C_BORDER,
        zerolinecolor=C_BORDER
    )

    fig.update_yaxes(
        color=C_TEXT,
        gridcolor=C_BORDER,
        zerolinecolor=C_BORDER
    )

    return fig


# ── Data ───────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading dataset…")
def get_data():
    path = os.path.join(BASE_DIR, "datasets", "eindhoven_merged.xlsx")
    df = load_lower_level(path)
    if df is None or df.empty:
        return pd.DataFrame()
    df.columns = df.columns.str.strip()

    # ── String columns (keep as text) ──────────────────────────────────────
    STR_COLS = ["Energy class", "Postcode", "Huisnummer", "Huisletter",
                "Building type", "Building subtype", "Building class",
                "Status", "Calculation type", "Postcode", "Projectnaam",
                "Projectobject", "Certificate holder", "SpeciesRecording",
                "Detailaanduiding", "labels"]
    for col in STR_COLS:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().replace("nan", pd.NA)

    # ── Numeric columns (coerce bad values to NaN) ─────────────────────────
    NUM_COLS = [
        "EnergieIndex", "EnergieIndexEMGForfaitair",
        "Primary Fossil Energy", "PrimaireFossieleEnergieEMGForfaitair",
        "AandeelHernieuwbareEnergie", "AandeelHernieuwbareEnergieEMGForfaitair",
        "Temperature exceedance", "Heat requirement",
        "EisEnergiebehoefte", "EisPrimaireFossieleEnergie",
        "EisAandeelHernieuwbareEnergie", "EisTemperatuuroverschrijding",
        "Calculated CO2 Emissions", "Calculated Energy Consumption",
        "Energiebehoefte", "Usable surfaceThermalZone", "Compactness",
        "Year of construction",
        # BAG / geometry
        "x_min", "x_max", "y_min", "y_max", "z_min", "z_max",
        "height", "n_points", "azimuth", "tilt",
        "footprint_area", "roof_area_est", "shadow_risk",
        "usable_roof_area", "n_panels", "installed_capacity_kw",
        "annual_energy_kwh", "annual_co2_kg",
    ]
    for col in NUM_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def safe(row, col):
    if col not in row.columns or row.empty:
        return None
    v = row[col].iloc[0]
    return None if pd.isna(v) else v


def fmt(val, decimals=1, suffix=""):
    if val is None:
        return "—"
    try:
        return f"{val:,.{decimals}f}{suffix}"
    except Exception:
        return str(val)


def kpi_html(label, value, unit, color):
    return (
        f'<div class="kpi-card">'
        f'<div class="top-bar" style="background:{color}"></div>'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-unit">{unit}</div>'
        f'</div>'
    )
# RD New (EPSG:28992) -> WGS84
transformer = Transformer.from_crs(
    "EPSG:28992",
    "EPSG:4326",
    always_xy=True
)

def rd_to_latlon(x, y):
    lon, lat = transformer.transform(x, y)
    return lat, lon


ENERGY_LABEL_SCORE = {
    "A++++": 10,
    "A+++": 9,
    "A++": 8,
    "A+": 7,
    "A": 6,
    "B": 5,
    "C": 4,
    "D": 3,
    "E": 2,
    "F": 1,
    "G": 0,
}
# ── Main ───────────────────────────────────────────────────────────────────
def run():
    st.markdown(STYLE, unsafe_allow_html=True)

    st.markdown(
        f"<h1 style='font-family:Syne,sans-serif;font-size:26px;color:{C_TEXT};"
        f"margin-bottom:2px;'>🏠 Unit Detail</h1>"
        f"<p style='color:{C_MUTED};font-size:12px;margin-bottom:20px;'>"
        "Energy · Solar · Building profile for a single housing unit</p>",
        unsafe_allow_html=True,
    )

    df = get_data()
    if df.empty:
        st.error("Dataset not loaded. Check /datasets/eindhoven_merged.xlsx")
        return

    # ── Filters ────────────────────────────────────────────────────────────
    postcodes = sorted(df["Postcode"].dropna().unique().tolist()) if "Postcode" in df.columns else []

    fc1, fc2, _ = st.columns([1, 1, 2])
    with fc1:
        sel_pc = st.selectbox(
            "Postcode", [""] + postcodes,
            format_func=lambda x: "Select or type…" if x == "" else x,
        )
    with fc2:
        if sel_pc and "Huisnummer" in df.columns:
            nums = sorted(
                df[df["Postcode"] == sel_pc]["Huisnummer"].dropna().unique().tolist(),
                key=lambda x: int(x) if x.isdigit() else 0,
            )
        else:
            nums = sorted(df["Huisnummer"].dropna().unique().tolist(),
                          key=lambda x: int(x) if x.isdigit() else 0) if "Huisnummer" in df.columns else []
        sel_nr = st.selectbox(
            "House Number", [""] + nums,
            format_func=lambda x: "Select or type…" if x == "" else x,
        )

    # ── Single row ────────────────────────────────────────────────────────
    mask = pd.Series([True] * len(df), index=df.index)
    if sel_pc:
        mask &= df["Postcode"] == sel_pc
    if sel_nr and "Huisnummer" in df.columns:
        mask &= df["Huisnummer"] == sel_nr
    row = df[mask].iloc[:1] if mask.any() else pd.DataFrame()

    # filtered = df[mask]

    # if filtered.empty:
    #     row = None
    # else:
    #     row = filtered.iloc[0]

    # if row is None:
    #     st.markdown(
    #         '<div class="placeholder">👆 Select a postcode and house number above<br>'
    #         '<span style="font-size:11px">Unit details will appear here</span></div>',
    #         unsafe_allow_html=True,
    #     )
    #     return

    # ── Extract values ─────────────────────────────────────────────────────
    ec          = safe(row, "Energy class") or "?"
    ec_color    = ENERGY_CLASS_COLORS.get(ec, C_MUTED)
    yr          = safe(row, "Year of construction")
    btype       = safe(row, "Building type") or ""
    bsubtype    = safe(row, "Building subtype") or ""
    cons        = safe(row, "Calculated Energy Consumption")
    co2         = safe(row, "Calculated CO2 Emissions")
    solar_kwh   = safe(row, "annual_energy_kwh")
    solar_co2   = safe(row, "annual_co2_kg")
    capacity_kw = safe(row, "installed_capacity_kw")
    n_panels    = safe(row, "n_panels")
    roof_area   = safe(row, "roof_area_est")
    usable_roof = safe(row, "usable_roof_area")
    shadow      = safe(row, "shadow_risk")
    tilt_val    = safe(row, "tilt")
    azimuth_val = safe(row, "azimuth")
    ei          = safe(row, "EnergieIndex")
    renew_pct   = safe(row, "AandeelHernieuwbareEnergie")
    fossil      = safe(row, "Primary Fossil Energy")
    surface     = safe(row, "Usable surfaceThermalZone")
    compact     = safe(row, "Compactness")
    heat_req    = safe(row, "Heat requirement")
    
 

    # ── Address banner ─────────────────────────────────────────────────────
    sub_parts = [s for s in [btype, bsubtype, f"Built {int(yr)}" if yr else ""] if s]
    st.markdown(
        f'<div class="addr-banner">'
        f'<div class="ec-badge" style="background:{ec_color}22;color:{ec_color};">{ec}</div>'
        f'<div>'
        f'<div class="addr-text">📍 {sel_pc} · Nr. {sel_nr}</div>'
        f'<div class="addr-sub">{" · ".join(sub_parts) or "Housing unit"}</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    # ── Derived actionable values ──────────────────────────────────────────
    ENERGY_PRICE   = 0.25    # €/kWh — Dutch avg residential
    #SOLAR_COST_KWP = 1200.0  # € per kWp installed (rough NL market)
    PANEL_PRICE = 500.0 

    energy_cost   = cons * ENERGY_PRICE           if cons        else None
    solar_savings = solar_kwh * ENERGY_PRICE       if solar_kwh   else None
    solar_invest  = n_panels * PANEL_PRICE if n_panels else None 
    payback_yrs   = solar_invest / solar_savings    if (solar_invest and solar_savings and solar_savings > 0) else None
  

    self_sufficiency = (
        min(100, (solar_kwh / cons) * 100)
        if solar_kwh is not None and cons is not None and cons > 0 else None)
  

    # Upgrade Priority Score 0–100
    score_parts = {}
    if ei is not None:
        score_parts["Inefficiency"]      = round(min(1.0, max(0.0, (ei - 0.5) / 3.5)) * 40, 1)
    if renew_pct is not None:
        score_parts["Low Renewable"]     = round(max(0.0, 1.0 - renew_pct / 100.0) * 20, 1)
    if solar_kwh is not None and cons is not None and cons > 0:
        score_parts["Solar Opportunity"] = round(min(1.0, solar_kwh / cons) * 25, 1)
    if co2 is not None:
        score_parts["CO₂ Level"]         = round(min(1.0, co2 / 5000.0) * 15, 1)
    score = round(sum(score_parts.values())) if score_parts else None

    priority_value = (
        "High Priority" if score is not None and score >= 65
        else "Medium Priority" if score is not None and score >= 35
        else "Low Priority" if score is not None
        else "—"
    )

    priority_color = (
        C_RED if priority_value == "High"
        else C_YELLOW if priority_value == "Medium"
        else C_ACCENT
    )

    # ── 6 KPI cards ────────────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Key Indicators</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="kpi-row">' +
        kpi_html("Building Type",   fmt(btype,1),  "",   C_YELLOW)  +
        
        kpi_html(
                "Current Energy Label",ec if ec else "—",
                "building efficiency class",ec_color) +

        kpi_html("Upgrade Priority",priority_value,"priority level", priority_color) +

        kpi_html("Energy Consumption",  fmt(cons, 0),       "kWh / year",  C_ACCENT)  +
        kpi_html("CO₂ Emissions",       fmt(co2, 1),        "kg / year",   C_RED)     +

        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
    '<div class="kpi-row">' +
        kpi_html("Number of solar panels`",
                 f"{n_panels}" if n_panels else "—",
                 "panels that fit on roof", C_ACCENT) +
        kpi_html(
            "Roof Area",
            f"{roof_area:,.0f} m²" if roof_area else "—",
            "estimated usable roof surface",C_ACCENT) +

        # kpi_html("Renewable Share",     fmt(renew_pct, 1, "%"), "",         C_ACCENT)  +
        kpi_html("Solar Potential",     fmt(solar_kwh, 0),  "kWh / year",  C_YELLOW)  +
        # kpi_html("Installed Capacity",  fmt(capacity_kw, 2),"kWp",         C_YELLOW)  +
        kpi_html("CO₂ Saved (Solar)",   fmt(solar_co2, 1),  "kg / year",   C_YELLOW)  +
       
        
        kpi_html(
            "Self-Sufficiency",
            f"{self_sufficiency:.0f}%" if self_sufficiency is not None else "—",
            "energy demand covered by solar",C_YELLOW) +

  '</div>',
    unsafe_allow_html=True,
)

    st.markdown("---")

 # Calculating longitude and latitude from RD coordinates if available
    x_min = safe(row, "x_min")
    x_max = safe(row, "x_max")
    y_min = safe(row, "y_min")
    y_max = safe(row, "y_max")

    lat = None
    lon = None

    if all(v is not None for v in [x_min, x_max, y_min, y_max]):

        center_x = (x_min + x_max) / 2
        center_y = (y_min + y_max) / 2

        lat, lon = rd_to_latlon(center_x, center_y)
    # ── Map ───────────────────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Property Location</div>', unsafe_allow_html=True)

    if lat is not None and lon is not None:

        map_df = pd.DataFrame({
            "lat": [lat],
            "lon": [lon],
        })
        map_df["icon"] = [{
        "url": "https://img.icons8.com/fluency/48/marker-storm.png",
        "width": 48,
        "height": 48,
        "anchorY": 48,
    }]
        st.pydeck_chart(
            pdk.Deck(
                #map_style="mapbox://styles/mapbox/dark-v11",
                map_style="light",

                initial_view_state=pdk.ViewState(
                    latitude=lat,
                    longitude=lon,
                    zoom=17,
                    pitch=35,
                ),

                
                # layers=[
                #     pdk.Layer(
                #         "ScatterplotLayer",
                #         data=map_df,
                #         get_position='[lon, lat]',
                #         get_fill_color=[255, 0, 0, 220],
                #         get_radius=80,
                #         pickable=True,
                #     )
                #     ],
                layers=[
                # Soft transparent circle around property
                pdk.Layer(
                    "ScatterplotLayer",
                    data=map_df,
                    get_position='[lon, lat]',
                    get_fill_color=[20, 184, 166, 90],   # transparent teal
                    get_radius=35,
                    pickable=True,
                ),

                # Proper location pin
                pdk.Layer(
                    "IconLayer",
                    data=map_df,
                    get_icon="icon",
                    get_size=4,
                    size_scale=15,
                    get_position='[lon, lat]',
                    pickable=True,
                )
            ],
                tooltip={
                    "html": f"""
                        <b>{sel_pc} {sel_nr}</b><br/>
                        Energy Label: {ec}
                    """,
                    "style": {
                        "backgroundColor": "#131c2b",
                        "color": "white"
                    },
                },
            ),
            width="stretch",
        )

    else:
        st.warning("No coordinate data available.")

    # ── Charts ────────────────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Visual Analysis</div>', unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)

    
 # ── Energy Label Benchmark Graph ─────────────────────────────

    with ch1:

        property_score = ENERGY_LABEL_SCORE.get(ec)

        benchmark_df = df.copy()

        benchmark_df = benchmark_df[
            benchmark_df["Energy class"].isin(ENERGY_LABEL_SCORE.keys())
        ]

        benchmark_df["label_score"] = benchmark_df["Energy class"].map(ENERGY_LABEL_SCORE)

        postcode_avg = None
        if sel_pc:
            pc_data = benchmark_df[benchmark_df["Postcode"] == sel_pc]
            if not pc_data.empty:
                postcode_avg = pc_data["label_score"].mean()

        city_avg = benchmark_df["label_score"].mean()

        if property_score is not None:

            labels = [
                "This Property",
                "Postcode Avg",
                "City Avg"
            ]

            values = [
                property_score,
                postcode_avg if postcode_avg is not None else 0,
                city_avg if city_avg is not None else 0,
            ]

            colors = [
                C_ACCENT,
                C_YELLOW,
                C_MUTED,
            ]

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker=dict(color=colors),
                text=[
                    ec,
                    f"{postcode_avg:.1f}" if postcode_avg else "—",
                    f"{city_avg:.1f}" if city_avg else "—",
                ],
                textposition="outside",
            ))

            fig.update_layout(
                title=dict(
                    text="Energy Label Benchmark",
                    font=dict(size=12, color=C_TEXT),
                ),

                xaxis=dict(
                    range=[0, 10],
                    gridcolor=C_BORDER,
                    tickvals=list(range(0, 11)),
                    ticktext=["G","F","E","D","C","B","A","A+","A++","A+++","A++++"],
                ),

                yaxis=dict(showgrid=False),

                showlegend=False,
                **CHART_BASE,
            )

            fig = apply_dark_chart(fig)

            st.plotly_chart(fig, width="stretch")

            st.markdown(
                f"<p style='font-size:10px;color:{C_MUTED};margin-top:-10px;'>"
                "Comparison of this property energy label against postcode and city averages."
                "</p>",
                unsafe_allow_html=True,
            )

        else:
            st.markdown(
                f'<div style="color:{C_MUTED};font-size:12px;padding:20px;">'
                'No energy label data available.</div>',
                unsafe_allow_html=True,
            )


    # ── Chart 2: Building profile radar ───────────────────────────────────
    # Puts the building's physical & thermal characteristics on a single
    # spider chart so you can instantly see where this unit sits relative
    # to its own normalised limits — e.g. compactness near max = well-insulated shape.
    with ch2:
        radar_items = []  # (label, value, max_ref)

        if ei is not None:
            radar_items.append(("Energy\nIndex", ei, 4.0))
        if heat_req is not None:
            radar_items.append(("Heat\nReq.", heat_req, 200.0))
        if compact is not None:
            radar_items.append(("Compact-\nness", compact, 2.0))
        if renew_pct is not None:
            radar_items.append(("Renewable\n%", renew_pct, 100.0))
        if tilt_val is not None:
            radar_items.append(("Roof\nTilt °", tilt_val, 90.0))
        if surface is not None:
            radar_items.append(("Thermal\nSurface", surface, 300.0))

        if len(radar_items) >= 3:
            r_labels = [x[0] for x in radar_items]
            r_norm   = [min(1.0, x[1] / x[2]) for x in radar_items]
            r_raw    = [x[1] for x in radar_items]

            # Close the polygon
            r_labels_c = r_labels + [r_labels[0]]
            r_norm_c   = r_norm   + [r_norm[0]]

            fig2 = go.Figure()

            # Filled area
            fig2.add_trace(go.Scatterpolar(
                r=r_norm_c,
                theta=r_labels_c,
                fill="toself",
                fillcolor="rgba(20,184,166,0.30)",
                line=dict(color=C_ACCENT, width=2),
                name="This unit",
                hovertemplate=[
                    f"<b>{r_labels[i]}</b><br>Value: {r_raw[i]:.2f}<br>Normalised: {r_norm[i]:.2f}<extra></extra>"
                    for i in range(len(r_labels))
                ] + ["<extra></extra>"],
            ))

            fig2.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1],
                        showticklabels=False,
                        gridcolor=C_BORDER,
                        linecolor=C_BORDER,
                    ),
                    angularaxis=dict(
                        gridcolor=C_BORDER,
                        linecolor=C_BORDER,
                        tickfont=dict(size=10, color=C_MUTED),
                    ),
                ),
                title=dict(text="Building Profile", font=dict(size=12, color=C_TEXT)),
                showlegend=False,
                **CHART_BASE,
            )
            fig2 = apply_dark_chart(fig2)
            st.plotly_chart(fig2, width="stretch")

            # Small legend explaining normalisation
            st.markdown(
                f"<p style='font-size:10px;color:{C_MUTED};margin-top:-10px;'>"
                "Each axis is normalised to a reference maximum. "
                "Outer edge = at or above reference value.</p>",
                unsafe_allow_html=True,
            )


    
    # ── Raw data toggle ───────────────────────────────────────────────────
    with st.expander("📋 All raw fields for this unit"):

        if row is not None and not row.empty:

            raw_df = row.T.reset_index()
            raw_df.columns = ["Field", "Value"]

            # Force both columns to string to avoid Arrow type errors
            raw_df["Field"] = raw_df["Field"].astype(str)
            raw_df["Value"] = raw_df["Value"].apply(
                lambda x: "—" if pd.isna(x) else str(x)
            )

            st.dataframe(
                raw_df,
                width="stretch",
                height=500,
                hide_index=True
            )

        else:
            st.warning("No unit selected.")