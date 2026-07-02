import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.data import load_province_level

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
)


def safe_value(df, col):
    if df.empty or col not in df.columns:
        return None
    val = df[col].iloc[0]
    return None if pd.isna(val) else val


def fmt(val, decimals=0, suffix=""):
    if val is None:
        return "—"
    return f"{val:,.{decimals}f}{suffix}"


def run():
    st.markdown(STYLE, unsafe_allow_html=True)

    st.markdown(
        f"""
        <h1 style='font-family:Syne,sans-serif;font-size:26px;color:{C_TEXT};margin-bottom:2px;'>
        🗺️ Province Level Dashboard
        </h1>
        <p style='color:{C_MUTED};font-size:12px;margin-bottom:20px;'>
        Aggregated VvE characteristics, energy labels, heating systems and housing stock patterns.
        </p>
        """,
        unsafe_allow_html=True,
    )

    vve_tables, energy_labels = load_province_level()

    table1 = vve_tables["table1"]
    table2 = vve_tables["table2"]
    table3 = vve_tables["table3"]
    table12 = vve_tables["table12"]


    provinces = sorted(
        table1[table1["Feature"] == "Province"]["Category"].dropna().unique()
    )

    selected_province = st.selectbox(
        "Province",
        ["All Netherlands"] + provinces
    )

    if selected_province == "All Netherlands":
        t1 = table1[table1["Feature"] == "Total Netherlands"]
        t2 = table2[table2["Feature"] == "Total Netherlands"]
        t3 = table3[table3["Feature"] == "Total Netherlands"]
        t12 = table12[table12["Feature"] == "Total Netherlands"]
        labels_df = energy_labels[energy_labels["Feature"] == "Total Netherlands"]
    else:
        t1 = table1[
            (table1["Feature"] == "Province") &
            (table1["Category"] == selected_province)
        ]
        t2 = table2[
            (table2["Feature"] == "Province") &
            (table2["Category"] == selected_province)
        ]
        t3 = table3[
            (table3["Feature"] == "Province") &
            (table3["Category"] == selected_province)
        ]
        t12 = table12[
            (table12["Feature"] == "Province") &
            (table12["Category"] == selected_province)
        ]
        labels_df = energy_labels[
            (energy_labels["Feature"] == "Province") &
            (energy_labels["Category"] == selected_province)
        ]

    if t1.empty or t12.empty:
        st.warning("No province data available for this selection.")
        return

    # ── KPI values ─────────────────────────────────────────────
    num_vves = safe_value(
        t1,
        "Number of homeowners' associations with at least 1 address with a residential function"
    )

    num_homes = safe_value(t3, "Number of homes")

    avg_gas_owner = safe_value(
        t12,
        "Owner-occupied homes: Average natural gas consumption (m3)"
    )

    avg_elec_owner = safe_value(
        t12,
        "Owner-occupied homes: Average Electricity Consumption (kWh)"
    )

    district_heating = safe_value(
        t12,
        "Owner-occupied homes: District heating (%)"
    )

    gas_dependent = safe_value(
        t12,
        "Owner-occupied homes: Heating type Individual central heating or block heating (number)"
    )

    owner_homes = safe_value(
        t12,
        "Owner-occupied homes (number)"
    )

    gas_dependency_pct = (
        (gas_dependent / owner_homes) * 100
        if gas_dependent is not None and owner_homes not in [None, 0]
        else None
    )
        # Percentage of homes with poor energy labels (D-G)
    poor_labels = (
        (safe_value(labels_df, "Energy label: D or E") or 0)
        +
        (safe_value(labels_df, "Energy label: F or G") or 0)
    )

    total_labels = (
        (safe_value(labels_df, "Energy label: A") or 0)
        +
        (safe_value(labels_df, "Energy label: B or C") or 0)
        +
        (safe_value(labels_df, "Energy label: D or E") or 0)
        +
        (safe_value(labels_df, "Energy label: F or G") or 0)
    )

    poor_labels_pct = (
        poor_labels / total_labels * 100
        if total_labels > 0
        else None
    )

    # ── KPI cards ─────────────────────────────────────────────
    st.markdown('<div class="sec-title">Province KPIs</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="kpi-row">' +
        kpi_html(
            "Number of VvEs",
            fmt(num_vves, 0),
            "homeowners associations",
            C_ACCENT
        ) +
        kpi_html(
            "Number of Homes",
            fmt(num_homes, 0),
            "homes belonging to VvEs",
            C_ACCENT
        ) +
        kpi_html(
            "Avg Natural Gas",
            fmt(avg_gas_owner, 0),
            "m³ / year",
            C_RED
        ) +
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="kpi-row">' +
        kpi_html(
            "Avg Electricity",
            fmt(avg_elec_owner, 0),
            "kWh / year",
            C_YELLOW
        ) +
            kpi_html(
        "Poor Energy Labels",
        fmt(poor_labels_pct, 1, "%"),
        "homes with label D-G",
        C_RED if poor_labels_pct and poor_labels_pct > 40 else C_YELLOW
        ) +
        kpi_html(
            "Gas Dependency",
            fmt(gas_dependency_pct, 1, "%"),
            "individual/block heating",
            C_RED
        ) +
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # ── Visuals ───────────────────────────────────────────────
    st.markdown('<div class="sec-title">Visual Analysis</div>', unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)

    # Energy label distribution
    with ch1:
        if not labels_df.empty:
            label_cols = [
                "Energy label: A",
                "Energy label: B or C",
                "Energy label: D or E",
                "Energy label: F or G",
                "Energy label: unknown",
            ]

            label_values = [
                safe_value(labels_df, c) or 0
                for c in label_cols
            ]

            label_names = ["A", "B/C", "D/E", "F/G", "Unknown"]

            fig1 = go.Figure()

            fig1.add_trace(go.Bar(
                x=label_names,
                y=label_values,
                marker=dict(color=[
                    C_ACCENT,
                    "#6ee7b7",
                    C_YELLOW,
                    C_RED,
                    C_MUTED
                ]),
                text=[f"{v:,.0f}" for v in label_values],
                textposition="outside",
            ))

            fig1.update_layout(
                title=dict(
                    text="Energy Label Distribution",
                    font=dict(size=12, color=C_TEXT)
                ),
                xaxis=dict(title="Energy label group"),
                yaxis=dict(title="Homes"),
                **CHART_BASE
            )

            fig1 = apply_dark_chart(fig1)
            st.plotly_chart(fig1, width="stretch")
        else:
            st.warning("No energy label data available.")

    # Main heating type distribution
    with ch2:
        heating_cols = {
            "Individual / Block Heating":
                "Owner-occupied homes: Heating type Individual central heating or block heating (number)",
            "District Heating + Gas":
                "Owner-occupied homes: Heating type District heating with gas (number)",
            "District Heating":
                "Owner-occupied homes: Heating type District heating without gas (number)",
            "Electric + Gas":
                "Houses for sale: Heating type Electric with gas (number)",
            "Electric":
                "Houses for sale: Heating type Electric without gas (number)",
            "Unknown":
                "Owner-occupied homes: Heating type Unknown (number)",
        }

        heating_values = [
            safe_value(t12, col) or 0
            for col in heating_cols.values()
        ]

        fig2 = go.Figure()

        fig2.add_trace(go.Bar(
            x=list(heating_cols.keys()),
            y=heating_values,
            marker=dict(color=C_YELLOW),
            text=[f"{v:,.0f}" for v in heating_values],
            textposition="outside",
        ))

        fig2.update_layout(
            title=dict(
                text="Main Heating Type Distribution",
                font=dict(size=12, color=C_TEXT)
            ),
            xaxis=dict(title="Heating type"),
            yaxis=dict(title="Homes"),
            **CHART_BASE
        )

        fig2 = apply_dark_chart(fig2)
        st.plotly_chart(fig2, width="stretch")

    ch3, ch4 = st.columns(2)

    # Construction year distribution
    with ch3:
        construction_cols = {
            "Before 1945": "Owner-occupied homes: Year of construction up to 1945 (number)",
            "1945–1965": "Owner-occupied homes: Year of construction 1945 to 1965 (number)",
            "1965–1985": "Owner-occupied homes: Year of construction 1965 to 1985 (number)",
            "1985–2005": "Owner-occupied homes: Year of construction 1985 to 2005 (number)",
            "2005+": "Owner-occupied homes: Year of construction from 2005 (number)",
            "Unknown": "Houses for sale: Year of construction Unknown (number)",
        }

        construction_values = [
            safe_value(t12, col) or 0
            for col in construction_cols.values()
        ]

        fig3 = go.Figure()

        fig3.add_trace(go.Bar(
            x=list(construction_cols.keys()),
            y=construction_values,
            marker=dict(color=C_ACCENT),
            text=[f"{v:,.0f}" for v in construction_values],
            textposition="outside",
        ))

        fig3.update_layout(
            title=dict(
                text="Construction Year Distribution",
                font=dict(size=12, color=C_TEXT)
            ),
            xaxis=dict(title="Construction period"),
            yaxis=dict(title="Homes"),
            **CHART_BASE
        )

        fig3 = apply_dark_chart(fig3)
        st.plotly_chart(fig3, width="stretch")

    # WOZ value distribution
    with ch4:
        woz_cols = {
            "< €150k": "WOZ value: less than €150,000",
            "€150k–€300k": "WOZ value: €150,000 - €299,999",
            "€300k–€450k": "WOZ value: €300,000 - €449,999",
            "€450k+": "WOZ value: €450,000 or more",
            "Unknown": "WOZ value: unknown",
        }

        woz_values = [
            safe_value(t3, col) or 0
            for col in woz_cols.values()
        ]

        fig4 = go.Figure()

        fig4.add_trace(go.Bar(
            x=list(woz_cols.keys()),
            y=woz_values,
            marker=dict(color=C_YELLOW),
            text=[f"{v:,.0f}" for v in woz_values],
            textposition="outside",
        ))

        fig4.update_layout(
            title=dict(
                text="WOZ Value Distribution",
                font=dict(size=12, color=C_TEXT)
            ),
            xaxis=dict(title="WOZ category"),
            yaxis=dict(title="Homes"),
            **CHART_BASE
        )

        fig4 = apply_dark_chart(fig4)
        st.plotly_chart(fig4, width="stretch")