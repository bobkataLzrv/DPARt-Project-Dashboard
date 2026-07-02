# pages/city_level.py
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from pages.lower_level import (
    STYLE,
    C_TEXT,
    C_MUTED,
    C_ACCENT,
    C_YELLOW,
    C_RED,
    C_CARD,
    C_BORDER,
    CHART_BASE,
    apply_dark_chart,
    kpi_html,
    get_data,
    ENERGY_CLASS_COLORS,
    ENERGY_LABEL_SCORE
)
# ── Palette ────────────────────────────────────────────────────────────────
C_BG      = "#0b1120"
#C_CARD    = "#131c2b"
C_BORDER  = "#22324a"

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


def run():

    st.markdown(STYLE, unsafe_allow_html=True)

    st.markdown(
        f"""
        <h1 style='font-family:Syne,sans-serif;
        font-size:26px;
        color:{C_TEXT};
        margin-bottom:2px;'>
        🌆 City Level Dashboard
        </h1>

        <p style='color:{C_MUTED};
        font-size:12px;
        margin-bottom:20px;'>
        Aggregated energy and solar insights at city level
        </p>
        """,
        unsafe_allow_html=True,
    )

    # ── Load data ──────────────────────────────────────────────
    df = get_data()

    if df.empty:
        st.error("Dataset not loaded.")
        return

    # ── Filters ────────────────────────────────────────────────
    cities = sorted(df["Gemeente"].dropna().unique()) if "Gemeente" in df.columns else []

    col1, col2 = st.columns(2)

    with col1:
        sel_city = st.selectbox("City", ["All"] + cities)

    with col2:
        if sel_city != "All":
            postcode_list = sorted(df[df["Gemeente"] == sel_city]["Postcode"].dropna().unique())
        else:
            postcode_list = sorted(df["Postcode"].dropna().unique())

        sel_pc = st.selectbox("Postcode", ["All"] + postcode_list)

    # ── Filtering ─────────────────────────────────────────────
    filtered = df.copy()

    if sel_city != "All":
        filtered = filtered[filtered["Gemeente"] == sel_city]

    if sel_pc != "All":
        filtered = filtered[filtered["Postcode"] == sel_pc]

    if filtered.empty:
        st.warning("No data for selected filters.")
        return

    # ── KPIs ──────────────────────────────────────────────────
    avg_energy = filtered["Calculated Energy Consumption"].mean()
    avg_co2 = filtered["Calculated CO2 Emissions"].mean()
    avg_solar = filtered["annual_energy_kwh"].mean()
    avg_panels = filtered["n_panels"].mean()
    avg_roof = filtered["roof_area_est"].mean()

    # ── Avg Self Sufficiency (0–100%) ─────────────────────────
    valid_df = filtered.copy()

    valid_df = valid_df[
        (valid_df["Calculated Energy Consumption"] > 0) &
        (valid_df["annual_energy_kwh"] >= 0)
    ]

    if not valid_df.empty:

        valid_df["self_sufficiency"] = (
            valid_df["annual_energy_kwh"] /
            valid_df["Calculated Energy Consumption"]
        ) * 100

        # Clamp each property 0–100%
        valid_df["self_sufficiency"] = (
            valid_df["self_sufficiency"]
            .clip(lower=0, upper=100)
        )

        avg_self_suff = valid_df["self_sufficiency"].mean()

    else:
        avg_self_suff = 0


    # ── KPI ROW 1 ─────────────────────────────────────────────
    st.markdown(
        '<div class="kpi-row">' +
        kpi_html(
            "Avg Energy Consumption",
            f"{avg_energy:,.0f}",
            "kWh / year",
            C_ACCENT
        ) +
        kpi_html(
            "Avg CO₂ Emissions",
            f"{avg_co2:,.0f}",
            "kg / year",
            C_RED
        ) +
        kpi_html(
            "Avg Solar Potential",
            f"{avg_solar:,.0f}",
            "kWh / year",
            C_YELLOW
        ) +
        '</div>',
        unsafe_allow_html=True,
    )

    # # ── KPI ROW 2 ─────────────────────────────────────────────
    # st.markdown(
    #     '<div class="kpi-row">' +
    #     kpi_html(
    #         "Avg Solar Panels",
    #         f"{avg_panels:.0f}",
    #         "panels",
    #         C_ACCENT
    #     ) +
    #     kpi_html(
    #         "Avg Roof Area",
    #         f"{avg_roof:.0f} m²",
    #         "roof surface",
    #         C_ACCENT
    #     ) +
      
    #     '</div>',
    #     unsafe_allow_html=True,
    # )

    # ── Visual Analysis ───────────────────────────────────────
    st.markdown('<div class="sec-title">Visual Analysis</div>', unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)

    # ── Energy Label Distribution ─────────────────────────────
    with ch1:

        label_counts = (
            filtered["Energy class"]
            .value_counts()
            .reindex(ENERGY_LABEL_SCORE.keys(), fill_value=0)
        )

        fig1 = go.Figure()

        fig1.add_trace(go.Bar(
            x=label_counts.index,
            y=label_counts.values,
            marker=dict(color=[ENERGY_CLASS_COLORS.get(x, C_MUTED) for x in label_counts.index])
        ))

        fig1.update_layout(
            title=dict(text="Energy Label Distribution", font=dict(size=12, color=C_TEXT)),
            xaxis=dict(title="Energy Label"),
            yaxis=dict(title="Buildings"),
            **CHART_BASE
        )

        fig1 = apply_dark_chart(fig1)
        st.plotly_chart(fig1, width="stretch")



    with ch2:

        bins = [0, 3000, 10000, float("inf")]
        labels = ["Low", "Medium", "High"]

        filtered["solar_bucket"] = pd.cut(
            filtered["annual_energy_kwh"],
            bins=bins,
            labels=labels,
            include_lowest=True
        )

        bucket_counts = (
            filtered["solar_bucket"]
            .value_counts()
            .reindex(labels, fill_value=0)
        )

        fig2 = go.Figure()

        fig2.add_trace(go.Bar(
            x=bucket_counts.index,
            y=bucket_counts.values,
            marker=dict(color=[C_RED, C_YELLOW, C_ACCENT])
        ))

        fig2.update_layout(
            title=dict(
                text="Solar Potential Categories",
                font=dict(size=12, color=C_TEXT)
            ),
            xaxis=dict(title="Potential Level"),
            yaxis=dict(title="Properties"),
            **CHART_BASE
        )

        fig2 = apply_dark_chart(fig2)

        st.plotly_chart(fig2, use_container_width=True)