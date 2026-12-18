import os
from datetime import timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="Chennai Air Quality | Analytics",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# THEME / CSS
# ------------------------------------------------------------
BG = "#0B1724"
PANEL = "#142A3B"
PANEL_ALT = "#192F42"
BORDER = "#29465B"
TEXT = "#F1F5F9"
MUTED = "#9FB2C2"
TEAL = "#35C6C0"
BLUE = "#67B7E1"
ORANGE = "#F4A261"
RED = "#E76F51"
GREEN = "#55C69A"

st.markdown(
    f"""
    <style>
    .stApp {{ background: {BG}; color: {TEXT}; }}
    [data-testid="stSidebar"] {{
        background: #102235;
        border-right: 1px solid {BORDER};
    }}
    [data-testid="stSidebar"] * {{ color: {TEXT}; }}
    h1, h2, h3, h4, p, label {{ color: {TEXT}; }}
    .block-container {{ padding-top: 1.7rem; padding-bottom: 2.4rem; max-width: 1500px; }}
    .eyebrow {{ color: {TEAL}; font-size: 0.76rem; letter-spacing: 0.14em; font-weight: 700; }}
    .hero-title {{ font-size: 2rem; line-height: 1.15; font-weight: 750; margin: 0.15rem 0 0.35rem 0; }}
    .hero-sub {{ color: {MUTED}; font-size: 0.94rem; margin-bottom: 1rem; }}
    .section-heading {{ font-size: 1.08rem; font-weight: 700; margin: 0.6rem 0 0.8rem 0; color: {TEXT}; }}
    .metric-card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px; padding: 17px 18px; min-height: 126px; }}
    .metric-label {{ color: {MUTED}; font-size: 0.78rem; letter-spacing: 0.045em; text-transform: uppercase; }}
    .metric-value {{ color: {TEAL}; font-size: 1.85rem; line-height: 1.35; font-weight: 750; margin-top: 7px; }}
    .metric-note {{ color: {MUTED}; font-size: 0.78rem; margin-top: 4px; }}
    .info-panel {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px; padding: 17px 19px; min-height: 112px; }}
    .info-title {{ color: {MUTED}; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; }}
    .info-value {{ color: {TEXT}; font-size: 1.22rem; font-weight: 700; margin-top: 8px; }}
    .info-note {{ color: {MUTED}; font-size: 0.8rem; margin-top: 5px; }}
    div[data-testid="stPlotlyChart"] {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 14px; padding: 8px; }}
    div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER}; border-radius: 12px; }}
    div[data-testid="stSelectbox"] > div > div {{ background: {PANEL}; }}
    hr {{ border-color: {BORDER}; }}
    .small-muted {{ color: {MUTED}; font-size: 0.82rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# DATA LOADING
# ------------------------------------------------------------
FILES = {
    "Royapuram": "cleaned_data/Royapuram_cleaned.csv",
    "Arumbakkam": "cleaned_data/Arumbakkam_cleaned.csv",
    "Perungudi": "cleaned_data/Perungudi_cleaned.csv",
    "Velachery": "cleaned_data/Velachery_cleaned.csv",
}

@st.cache_data(show_spinner="Loading cleaned monitoring data...")
def load_data():
    stations = {}
    for station, path in FILES.items():
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Could not find {path}. Keep the cleaned_data folder beside app.py."
            )
        frame = pd.read_csv(path)
        if "Timestamp" not in frame.columns:
            raise ValueError(f"Timestamp column is missing in {path}.")
        frame["Timestamp"] = pd.to_datetime(
            frame["Timestamp"], errors="coerce", utc=True
        ).dt.tz_convert("Asia/Kolkata")
        frame = frame.dropna(subset=["Timestamp"]).sort_values("Timestamp")
        for col in frame.columns:
            if col not in ["Timestamp", "Station Name", "City", "State"]:
                if col != "Station ID":
                    frame[col] = pd.to_numeric(frame[col], errors="coerce")
        frame["Area"] = station
        stations[station] = frame
    return stations

try:
    station_data = load_data()
except Exception as exc:
    st.error(f"Data could not be loaded: {exc}")
    st.stop()

all_data = pd.concat(station_data.values(), ignore_index=True, sort=False)
all_data = all_data.sort_values("Timestamp")

# Keep pollutants measured in concentration units comparable as µg/m³.
# CO is intentionally excluded from cross-pollutant ranking and the donut because
# its source unit is commonly mg/m³ and must be verified before comparison.
POLLUTANT_CANDIDATES = [
    "PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO (µg/m³)", "NO2 (µg/m³)",
    "NOx (ppb)", "NH3 (µg/m³)", "SO2 (µg/m³)", "Ozone (µg/m³)",
    "Benzene (µg/m³)", "Toluene (µg/m³)", "Xylene (µg/m³)",
    "Eth-Benzene (µg/m³)", "MP-Xylene (µg/m³)",
]
# Only use columns whose names explicitly identify µg/m³ for concentration comparisons.
UGM3_POLLUTANTS = [c for c in POLLUTANT_CANDIDATES if "(µg/m³)" in c]
PM25 = "PM2.5 (µg/m³)"
PM10 = "PM10 (µg/m³)"


# ------------------------------------------------------------
# CPCB NATIONAL AQI - DAILY CALCULATION
# ------------------------------------------------------------
# These pollutant breakpoints are the Indian National AQI concentration
# breakpoints. This implementation uses the available 24-hour pollutants.
# For this 15-minute dataset, 64 valid readings = 16 hours of coverage.
AQI_POLLUTANT_BREAKPOINTS = {
    PM25: [0, 30, 60, 90, 120, 250],
    PM10: [0, 50, 100, 250, 350, 430],
    "NO2 (µg/m³)": [0, 40, 80, 180, 280, 400],
    "SO2 (µg/m³)": [0, 40, 80, 380, 800, 1600],
    "NH3 (µg/m³)": [0, 200, 400, 800, 1200, 1800],
}
AQI_INDEX_BREAKPOINTS = [0, 50, 100, 200, 300, 400, 500]


def pollutant_subindex(concentration, concentration_breakpoints):
    """Convert a 24-hour pollutant mean to its CPCB AQI sub-index."""
    if pd.isna(concentration):
        return None

    value = max(0.0, float(concentration))
    index_points = AQI_INDEX_BREAKPOINTS

    # The CPCB Severe band is open-ended. Without an upper concentration
    # breakpoint, an exact value between 401 and 500 cannot be interpolated.
    # Report the lower bound of the Severe band instead of jumping to 500.
    if value > concentration_breakpoints[-1]:
        return 401.0

    for i in range(len(concentration_breakpoints) - 1):
        low_c = concentration_breakpoints[i]
        high_c = concentration_breakpoints[i + 1]
        if low_c <= value <= high_c:
            low_i = index_points[i]
            high_i = index_points[i + 1]
            return low_i + ((high_i - low_i) * (value - low_c) / (high_c - low_c))

    return None


def get_aqi_category(aqi):
    if aqi <= 50:
        return "Good", "#55C69A"
    if aqi <= 100:
        return "Satisfactory", "#A8D66D"
    if aqi <= 200:
        return "Moderate", "#E9C46A"
    if aqi <= 300:
        return "Poor", "#F4A261"
    if aqi <= 400:
        return "Very Poor", "#E76F51"
    return "Severe", "#C44536"


def calculate_period_aqi(frame):
    """
    Calculate daily CPCB-style AQI per station, then return the worst
    valid daily AQI in the selected period. Each 24-hour pollutant needs
    at least 16 hours (64 quarter-hour readings). At least 3 pollutants,
    including PM2.5 or PM10, are required for an overall AQI.
    """
    if frame.empty or "Timestamp" not in frame.columns:
        return None

    usable = {
        pollutant: breakpoints
        for pollutant, breakpoints in AQI_POLLUTANT_BREAKPOINTS.items()
        if pollutant in frame.columns
    }
    if not usable:
        return None

    working = frame[["Timestamp", "Area"] + list(usable)].copy()
    working["Day"] = working["Timestamp"].dt.date
    daily_results = []

    for (area, day), group in working.groupby(["Area", "Day"]):
        subindices = {}
        for pollutant, breakpoints in usable.items():
            valid = group[pollutant].dropna()
            # Source observations are at 15-minute intervals: 64 readings = 16 hours.
            if len(valid) >= 64:
                daily_mean = valid.mean()
                subindex = pollutant_subindex(daily_mean, breakpoints)
                if subindex is not None:
                    subindices[pollutant] = subindex

        has_particulate = PM25 in subindices or PM10 in subindices
        if len(subindices) >= 3 and has_particulate:
            daily_results.append({
                "Area": area,
                "Day": day,
                "AQI": max(subindices.values()),
                "Dominant pollutant": max(subindices, key=subindices.get),
            })

    if not daily_results:
        return None

    # Report the worst valid daily AQI in the selected date range.
    return max(daily_results, key=lambda item: item["AQI"])

# ------------------------------------------------------------
# SIDEBAR FILTERS
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🌍 CHENNAI AQ")
    st.caption("AIR QUALITY MONITORING & ANALYTICS")
    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Area Analysis", "Pollutant Analysis", "About Project"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("### FILTERS")
    selected_area = st.selectbox(
        "Monitoring area",
        ["All Areas", "Velachery", "Royapuram", "Arumbakkam", "Perungudi"],
    )
    period = st.selectbox(
        "Time period",
        ["Last 7 Days", "Last 30 Days", "Last 6 Months", "Last 1 Year", "All Time", "Custom Range"],
        index=1,
    )

    global_min = all_data["Timestamp"].min().date()
    global_max = all_data["Timestamp"].max().date()
    area_source = all_data if selected_area == "All Areas" else station_data[selected_area]
    data_min = area_source["Timestamp"].min().date()
    data_max = area_source["Timestamp"].max().date()

    if period == "Custom Range":
        date_value = st.date_input(
            "Choose date range",
            value=(data_min, data_max),
            min_value=data_min,
            max_value=data_max,
        )
        if isinstance(date_value, tuple) and len(date_value) == 2:
            start_date, end_date = date_value
        elif isinstance(date_value, tuple) and len(date_value) == 1:
            start_date = end_date = date_value[0]
        else:
            start_date = end_date = data_max
    else:
        end_date = data_max
        days = {
            "Last 7 Days": 7,
            "Last 30 Days": 30,
            "Last 6 Months": 183,
            "Last 1 Year": 365,
            "All Time": None,
        }[period]
        start_date = data_min if days is None else max(data_min, end_date - timedelta(days=days - 1))
        st.caption(f"{start_date.strftime('%d %b %Y')} — {end_date.strftime('%d %b %Y')}")

    st.divider()
    st.caption("CHENNAI, TAMIL NADU · TIMEZONE: IST")

# ------------------------------------------------------------
# FILTER SELECTED DATA
# ------------------------------------------------------------
start_ts = pd.Timestamp(start_date).tz_localize("Asia/Kolkata")
end_ts = (pd.Timestamp(end_date) + pd.Timedelta(days=1)).tz_localize("Asia/Kolkata")
period_data = area_source[
    (area_source["Timestamp"] >= start_ts) & (area_source["Timestamp"] < end_ts)
].copy()

if selected_area == "All Areas":
    comparison_source = all_data
else:
    # Area comparison always compares all four stations over the same selected date window.
    comparison_source = all_data
comparison_data = comparison_source[
    (comparison_source["Timestamp"] >= start_ts) & (comparison_source["Timestamp"] < end_ts)
].copy()

# ------------------------------------------------------------
# COMMON CHART STYLE
# ------------------------------------------------------------
def style_chart(fig, height=330):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, family="Arial"),
        margin=dict(l=18, r=18, t=48, b=24),
        height=height,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="#0B1724", font_color=TEXT),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor=BORDER)
    fig.update_yaxes(gridcolor="#294052", zeroline=False, title_font_color=MUTED)
    return fig


def metric_card(container, label, value, note):
    container.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def available_mean(frame, column):
    if column not in frame.columns:
        return None
    value = frame[column].mean()
    return None if pd.isna(value) else float(value)

# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">ENVIRONMENTAL INTELLIGENCE · CHENNAI</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Chennai Air Quality Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="hero-sub">Monitoring insights for <b>{selected_area}</b> · '
    f'{start_date.strftime("%d %b %Y")} to {end_date.strftime("%d %b %Y")} · '
    'All timestamps shown in Indian Standard Time (IST)</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# DASHBOARD PAGE
# ------------------------------------------------------------
if page == "Dashboard":
    st.markdown('<div class="section-heading">AIR QUALITY OVERVIEW</div>', unsafe_allow_html=True)
    pm25_avg = available_mean(period_data, PM25)
    pm10_avg = available_mean(period_data, PM10)
    station_count = period_data["Area"].nunique() if not period_data.empty else 0
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    aqi_result = calculate_period_aqi(period_data)
    if aqi_result is None:
        metric_card(
            c1, "AIR QUALITY ASSESSMENT", "Insufficient data",
            "CPCB AQI needs at least 3 valid pollutants, including PM2.5 or PM10, with 16 hours of data per pollutant."
        )
    else:
        aqi_value = int(round(aqi_result["AQI"]))
        aqi_category, aqi_color = get_aqi_category(aqi_value)
        aqi_display = "401+" if aqi_value >= 401 else str(aqi_value)
        c1.markdown(
            f'<div class="metric-card" style="border-color:{aqi_color}">'
            f'<div class="metric-label">AIR QUALITY ASSESSMENT</div>'
            f'<div class="metric-value compact" style="color:{aqi_color}">{aqi_category}</div>'
            f'<div class="metric-note">Worst station-day AQI: {aqi_display} · {aqi_result["Area"]} · '
            f'{pd.Timestamp(aqi_result["Day"]).strftime("%d %b %Y")}</div></div>',
            unsafe_allow_html=True,
        )
    metric_card(c2, "AVERAGE PM2.5", f"{pm25_avg:.1f} µg/m³" if pm25_avg is not None else "N/A", "Mean of available readings in selected period")
    metric_card(c3, "AVERAGE PM10", f"{pm10_avg:.1f} µg/m³" if pm10_avg is not None else "N/A", "Mean of available readings in selected period")
    metric_card(c4, "MONITORING AREAS", f"{station_count:02d}", "Stations represented in this selection")

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    # Data status is deliberately separate from health/AQI classification.
    pm_cols = [c for c in [PM25, PM10] if c in period_data.columns]
    high_flags = 0
    if pm_cols and not period_data.empty:
        high_flags = int((period_data[pm_cols] >= 900).sum().sum())
    if period_data.empty:
        status_text = "No readings in selected period"
        status_note = "Choose another date range or monitoring area."
        status_color = ORANGE
    elif high_flags > 0:
        status_text = "Review flagged high readings"
        status_note = f"{high_flags:,} PM2.5 / PM10 readings are ≥900 µg/m³. They are flagged for review, not automatically deleted."
        status_color = ORANGE
    else:
        status_text = "Data available · AQI pending"
        status_note = "An air-health category will be shown only after CPCB averaging and data-coverage rules are applied."
        status_color = TEAL
    st.markdown(
        f'<div class="info-panel"><div class="info-title">DATA & AIR-QUALITY STATUS</div>'
        f'<div class="info-value" style="color:{status_color}">{status_text}</div>'
        f'<div class="info-note">{status_note}</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    # Two core particulate indicators, summarized at daily or monthly resolution.
    st.markdown('<div class="section-heading">POLLUTION TREND</div>', unsafe_allow_html=True)
    if period_data.empty or not any(c in period_data.columns for c in [PM25, PM10]):
        st.info("No PM2.5 or PM10 readings are available for this selection.")
    else:
        chart_data = period_data[["Timestamp", "Area"] + [c for c in [PM25, PM10] if c in period_data.columns]].copy()
        chart_data["Date"] = chart_data["Timestamp"].dt.floor("D")
        # Use daily means for short windows and monthly means for longer windows.
        if (end_date - start_date).days > 45:
            chart_data["Period"] = chart_data["Timestamp"].dt.to_period("M").dt.to_timestamp()
            x_col = "Period"
            x_title = "Month"
        else:
            chart_data["Period"] = chart_data["Date"]
            x_col = "Period"
            x_title = "Date"
        value_cols = [c for c in [PM25, PM10] if c in chart_data.columns]
        trend_data = chart_data.groupby(x_col, as_index=False)[value_cols].mean().melt(
            id_vars=x_col, var_name="Pollutant", value_name="Concentration"
        )
        trend_data["Pollutant"] = trend_data["Pollutant"].str.replace(" (µg/m³)", "", regex=False)
        left, right = st.columns([1.55, 1], gap="large")
        with left:
            fig_trend = px.line(
                trend_data, x=x_col, y="Concentration", color="Pollutant",
                markers=True, color_discrete_map={"PM2.5": TEAL, "PM10": ORANGE},
                labels={x_col: x_title, "Concentration": "Concentration (µg/m³)"},
                title="PM2.5 & PM10 · concentration over time",
            )
            fig_trend = style_chart(fig_trend, 350)
            st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
        with right:
            # Compare mean concentrations only for pollutants explicitly stored in µg/m³.
            # PM2.5 is omitted from the donut because it is a subset of PM10.
            donut_cols = [c for c in UGM3_POLLUTANTS if c in period_data.columns and c != PM25]
            donut_values = []
            for col in donut_cols:
                mean_value = period_data[col].mean()
                if pd.notna(mean_value) and mean_value > 0:
                    donut_values.append((col.replace(" (µg/m³)", ""), mean_value))
            st.markdown('<div class="section-heading">POLLUTANT CONCENTRATION PROFILE</div>', unsafe_allow_html=True)
            if donut_values:
                donut_df = pd.DataFrame(donut_values, columns=["Pollutant", "Mean concentration"])
                fig_donut = px.pie(
                    donut_df, names="Pollutant", values="Mean concentration", hole=0.62,
                    color_discrete_sequence=[TEAL, BLUE, ORANGE, RED, "#9B8AFB", GREEN, "#D98BCB"],
                    title="Relative share of measured concentrations",
                )
                fig_donut.update_traces(textposition="inside", texttemplate="%{percent}",
                                        hovertemplate="%{label}<br>Mean: %{value:.2f} µg/m³<extra></extra>")
                fig_donut = style_chart(fig_donut, 350)
                fig_donut.update_layout(showlegend=True, legend=dict(orientation="v", x=1.0, y=0.5, font=dict(size=10)))
                st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})
                st.caption("Share is calculated among available mean concentrations in µg/m³; it is not the percentage composition of air. PM2.5 is excluded to avoid double-counting its overlap with PM10.")
            else:
                st.info("No comparable µg/m³ pollutant measurements are available for this selection.")

    # Highest average measured pollutant and data coverage.
    st.markdown('<div class="section-heading">KEY FINDINGS</div>', unsafe_allow_html=True)
    key1, key2 = st.columns([1, 1], gap="large")
    ranked = []
    for col in UGM3_POLLUTANTS:
        if col in period_data.columns:
            value = period_data[col].mean()
            if pd.notna(value):
                ranked.append((col.replace(" (µg/m³)", ""), float(value)))
    with key1:
        if ranked:
            highest_name, highest_value = max(ranked, key=lambda x: x[1])
            st.markdown(
                f'<div class="info-panel"><div class="info-title">HIGHEST MEAN CONCENTRATION</div>'
                f'<div class="info-value">{highest_name}</div>'
                f'<div class="info-note">{highest_value:.2f} µg/m³ · highest average among available comparable µg/m³ pollutants. This is concentration, not toxicity.</div></div>',
                unsafe_allow_html=True,
            )
        else:
            st.info("No pollutant concentration data available to rank.")
    with key2:
        if period_data.empty:
            coverage_text = "No readings"
            coverage_note = "No records match the selected area and time period."
        else:
            total_cells = max(1, len(period_data) * max(1, len(UGM3_POLLUTANTS)))
            present_cols = [c for c in UGM3_POLLUTANTS if c in period_data.columns]
            valid_cells = int(period_data[present_cols].notna().sum().sum()) if present_cols else 0
            coverage_pct = 100 * valid_cells / max(1, len(period_data) * max(1, len(present_cols)))
            coverage_text = f"{coverage_pct:.1f}%"
            coverage_note = "Available pollutant cells across columns present at this station; not a sensor uptime estimate."
        st.markdown(
            f'<div class="info-panel"><div class="info-title">POLLUTANT DATA COMPLETENESS</div>'
            f'<div class="info-value">{coverage_text}</div>'
            f'<div class="info-note">{coverage_note}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-heading">AREA-WISE PM COMPARISON</div>', unsafe_allow_html=True)
    if comparison_data.empty:
        st.info("No area comparison data available for this date range.")
    else:
        area_rows = []
        for name, frame in comparison_data.groupby("Area"):
            row = {"Area": name}
            for pollutant, label in [(PM25, "PM2.5"), (PM10, "PM10")]:
                row[label] = frame[pollutant].mean() if pollutant in frame.columns else None
            area_rows.append(row)
        area_df = pd.DataFrame(area_rows).melt(id_vars="Area", var_name="Pollutant", value_name="Mean concentration")
        area_df = area_df.dropna(subset=["Mean concentration"])
        if not area_df.empty:
            fig_area = px.bar(
                area_df, x="Area", y="Mean concentration", color="Pollutant", barmode="group",
                color_discrete_map={"PM2.5": TEAL, "PM10": ORANGE},
                labels={"Mean concentration": "Mean concentration (µg/m³)"},
                title="Average particulate concentration by monitoring station",
            )
            fig_area = style_chart(fig_area, 330)
            st.plotly_chart(fig_area, use_container_width=True, config={"displayModeBar": False})

# ------------------------------------------------------------
# AREA ANALYSIS PAGE
# ------------------------------------------------------------
elif page == "Area Analysis":
    st.markdown('<div class="section-heading">AREA-WISE AIR QUALITY COMPARISON</div>', unsafe_allow_html=True)
    rows = []
    for name, frame in comparison_data.groupby("Area"):
        rows.append({
            "Monitoring area": name,
            "Average PM2.5 (µg/m³)": frame[PM25].mean() if PM25 in frame.columns else None,
            "Average PM10 (µg/m³)": frame[PM10].mean() if PM10 in frame.columns else None,
            "PM2.5 readings": int(frame[PM25].count()) if PM25 in frame.columns else 0,
            "PM10 readings": int(frame[PM10].count()) if PM10 in frame.columns else 0,
        })
    area_table = pd.DataFrame(rows)
    st.dataframe(area_table.round(2), use_container_width=True, hide_index=True)
    if not area_table.empty:
        chart_area = area_table.melt(id_vars="Monitoring area", value_vars=["Average PM2.5 (µg/m³)", "Average PM10 (µg/m³)"], var_name="Pollutant", value_name="Mean concentration")
        fig = px.bar(chart_area, x="Monitoring area", y="Mean concentration", color="Pollutant", barmode="group", title="Station comparison for selected time period", color_discrete_sequence=[TEAL, ORANGE])
        st.plotly_chart(style_chart(fig, 380), use_container_width=True, config={"displayModeBar": False})
    st.caption("Comparisons use each station's available cleaned readings over the same selected date window. Missing values are not treated as zero.")

# ------------------------------------------------------------
# POLLUTANT ANALYSIS PAGE
# ------------------------------------------------------------
elif page == "Pollutant Analysis":
    st.markdown('<div class="section-heading">INDIVIDUAL POLLUTANT ANALYSIS</div>', unsafe_allow_html=True)
    available_pollutants = [c for c in POLLUTANT_CANDIDATES if c in period_data.columns]
    if not available_pollutants:
        st.info("No pollutant columns are available for this station and time period.")
    else:
        selected_pollutant = st.selectbox("Choose pollutant", available_pollutants)
        pollutant_values = period_data[["Timestamp", "Area", selected_pollutant]].dropna().copy()
        if pollutant_values.empty:
            st.info("No valid readings for this pollutant in the selected period.")
        else:
            avg = pollutant_values[selected_pollutant].mean()
            maximum = pollutant_values[selected_pollutant].max()
            minimum = pollutant_values[selected_pollutant].min()
            a, b, c = st.columns(3)
            metric_card(a, "AVERAGE", f"{avg:.2f}", selected_pollutant)
            metric_card(b, "MAXIMUM", f"{maximum:.2f}", "Highest recorded value in selection")
            metric_card(c, "MINIMUM", f"{minimum:.2f}", "Lowest recorded value in selection")
            pollutant_values["Date"] = pollutant_values["Timestamp"].dt.floor("D")
            if (end_date - start_date).days > 45:
                pollutant_values["Period"] = pollutant_values["Timestamp"].dt.to_period("M").dt.to_timestamp()
                x = "Period"
                values = pollutant_values.groupby(x, as_index=False)[selected_pollutant].mean()
            else:
                x = "Timestamp"
                values = pollutant_values
            fig = px.line(values, x=x, y=selected_pollutant, markers=True, title=f"{selected_pollutant} trend")
            st.plotly_chart(style_chart(fig, 390), use_container_width=True, config={"displayModeBar": False})
            if selected_area == "All Areas":
                by_area = pollutant_values.groupby("Area", as_index=False)[selected_pollutant].mean()
                fig2 = px.bar(by_area, x="Area", y=selected_pollutant, color="Area", title=f"{selected_pollutant} · station comparison")
                st.plotly_chart(style_chart(fig2, 320), use_container_width=True, config={"displayModeBar": False})

# ------------------------------------------------------------
# ABOUT PAGE
# ------------------------------------------------------------
else:
    st.markdown('<div class="section-heading">ABOUT THIS PROJECT</div>', unsafe_allow_html=True)
    st.markdown(
        """
        This dashboard analyses cleaned air-quality observations from four Chennai monitoring stations:
        **Royapuram, Arumbakkam, Perungudi and Velachery.**

        - Source data are loaded from the station-specific files in `cleaned_data/`.
        - Source timestamps are converted from UTC to **Asia/Kolkata (IST)** before filtering.
        - Daily and period averages use available observations; missing values are not converted to zero.
        - The trend charts aggregate short-period selections by day and longer selections by month.
        - Very high PM readings are flagged for review, not automatically removed.

        **AQI method:** The dashboard provides an academic, CPCB-based daily AQI estimate using available 24-hour PM2.5, PM10, NO2, SO2 and NH3 means, CPCB concentration breakpoints, and the maximum valid pollutant sub-index. A pollutant is used only when at least 16 hours of 15-minute readings are available. Overall AQI requires at least three valid pollutants, including PM2.5 or PM10. The assessment card reports the worst valid station-day AQI in the selected period. For the open-ended Severe concentration band, the card reports 401+ rather than inventing an exact value up to 500. The calculation uses the cleaned dataset, so interpolated short-gap values may contribute to coverage; it is not an official station-reported AQI.
        """
    )

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------
st.divider()
st.markdown(
    f'<div style="text-align:center;color:{MUTED};font-size:0.78rem;letter-spacing:0.06em;">'
    'CHENNAI AIR QUALITY ANALYTICS · ACADEMIC PROJECT · CLEANED MONITORING DATA</div>',
    unsafe_allow_html=True,
)
