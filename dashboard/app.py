"""
Ethiopia Financial Inclusion Forecasting — Streamlit Dashboard

Overview, Historical Trends, Forecasts, Scenario Analysis, and About pages with
cached data loading, sidebar navigation, KPI/summary cards, interactive Plotly
charts, and CSV download exports.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
ENRICHED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ethiopia_fi_enriched.xlsx"
REPORTS_DIR = PROJECT_ROOT / "reports"
BASELINE_FORECAST_CSV = REPORTS_DIR / "baseline_forecast_summary.csv"
EVENT_AUG_FORECAST_CSV = REPORTS_DIR / "event_augmented_forecast_comparison.csv"
UNCERTAINTY_BOUNDS_CSV = REPORTS_DIR / "forecast_uncertainty_bounds.csv"
SCENARIO_FORECAST_CSV = REPORTS_DIR / "scenario_forecast_comparison.csv"
SCENARIO_SUMMARY_CSV = REPORTS_DIR / "scenario_summary.csv"

FUTURE_YEARS = (2025, 2026, 2027)

# UI label -> CSV scenario name
SCENARIO_UI_MAP = {
    "Optimistic": "Optimistic",
    "Base": "Base Case",
    "Pessimistic": "Pessimistic",
}

# Chart colour language (aligned with analysis notebooks)
COLOR_PRIMARY = "#2A6F97"
COLOR_ACCENT = "#E29578"
COLOR_GREEN = "#5C8A5A"
COLOR_GREY = "#6B7280"
PLOTLY_TEMPLATE = "plotly_white"

SCENARIO_COLORS = {
    "Optimistic": COLOR_GREEN,
    "Base Case": COLOR_ACCENT,
    "Pessimistic": "#B23A48",
}

# ---------------------------------------------------------------------------
# Page configuration (must be the first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Ethiopia Financial Inclusion Forecast",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Navigation labels (sidebar radio / select options)
NAV_PAGES = (
    "Overview",
    "Historical Trends",
    "Forecasts",
    "Scenarios",
    "About",
)


# ===========================================================================
# Data loading
# ===========================================================================
@st.cache_data(show_spinner="Loading enriched dataset…")
def load_data(data_path: str | Path = ENRICHED_DATA_PATH) -> pd.DataFrame:
    """Load the enriched unified dataset and return a single tidy DataFrame.

    Reads both workbook sheets (main records + impact links), concatenates them,
    and caches the result so Streamlit does not re-read Excel on every rerun.
    """
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Enriched dataset not found at: {path}\n"
            "Run the enrichment script / notebooks first so "
            "`data/processed/ethiopia_fi_enriched.xlsx` exists."
        )

    main = pd.read_excel(path, sheet_name="ethiopia_fi_unified_data")
    impact = pd.read_excel(path, sheet_name="Impact_sheet")
    df = pd.concat([main, impact], ignore_index=True)
    return df


# ===========================================================================
# Shared data helpers (Overview)
# ===========================================================================
def _national_observations(df: pd.DataFrame) -> pd.DataFrame:
    """Filter to national, all-gender observation rows with a calendar year."""
    obs = df[df["record_type"] == "observation"].copy()
    obs["year"] = pd.to_datetime(obs["observation_date"], errors="coerce").dt.year
    if "gender" in obs.columns:
        obs = obs[obs["gender"].fillna("all") == "all"]
    if "location" in obs.columns:
        obs = obs[obs["location"].fillna("national") == "national"]
    return obs.dropna(subset=["year", "value_numeric"])


def series_for(df: pd.DataFrame, indicator_code: str) -> pd.Series:
    """Return a sorted year -> value Series for one indicator (national)."""
    obs = _national_observations(df)
    s = obs[obs["indicator_code"] == indicator_code]
    return s.groupby("year")["value_numeric"].mean().sort_index()


def _pct_growth(current: float, previous: float) -> float | None:
    """Percentage growth from previous to current; None if undefined."""
    if previous is None or previous == 0 or current is None:
        return None
    return (current - previous) / abs(previous) * 100.0


def _latest_two(series: pd.Series) -> tuple[float | None, int | None, float | None, int | None]:
    """Return (latest_value, latest_year, prior_value, prior_year)."""
    if series.empty:
        return None, None, None, None
    latest_year = int(series.index[-1])
    latest_val = float(series.iloc[-1])
    if len(series) < 2:
        return latest_val, latest_year, None, None
    prior_year = int(series.index[-2])
    prior_val = float(series.iloc[-2])
    return latest_val, latest_year, prior_val, prior_year


def compute_overview_kpis(df: pd.DataFrame) -> dict:
    """Compute KPI values and growth rates for the Overview page."""
    own = series_for(df, "ACC_OWNERSHIP")
    mm = series_for(df, "ACC_MM_ACCOUNT")
    telebirr = series_for(df, "USG_TELEBIRR_USERS")
    mpesa = series_for(df, "USG_MPESA_USERS")

    own_val, own_yr, own_prev, own_prev_yr = _latest_two(own)
    mm_val, mm_yr, mm_prev, mm_prev_yr = _latest_two(mm)

    # Combined registered mobile-money users at the latest common/max year available
    mm_users = None
    mm_users_year = None
    mm_users_prev = None
    mm_users_prev_year = None
    if not telebirr.empty or not mpesa.empty:
        years = sorted(set(telebirr.index.astype(int)) | set(mpesa.index.astype(int)))
        combined = {}
        for y in years:
            t = float(telebirr.get(y, 0) or 0)
            m = float(mpesa.get(y, 0) or 0)
            if t or m:
                combined[y] = t + m
        if combined:
            cy = sorted(combined)
            mm_users_year = cy[-1]
            mm_users = combined[cy[-1]]
            if len(cy) >= 2:
                mm_users_prev_year = cy[-2]
                mm_users_prev = combined[cy[-2]]

    n_events = int((df["record_type"] == "event").sum())
    obs = _national_observations(df)
    n_indicators = int(obs["indicator_code"].nunique()) if not obs.empty else 0

    return {
        "ownership": {
            "value": own_val,
            "year": own_yr,
            "prev": own_prev,
            "prev_year": own_prev_yr,
            "growth_pct": _pct_growth(own_val, own_prev) if own_prev is not None else None,
        },
        "digital_payment": {
            "value": mm_val,
            "year": mm_yr,
            "prev": mm_prev,
            "prev_year": mm_prev_yr,
            "growth_pct": _pct_growth(mm_val, mm_prev) if mm_prev is not None else None,
        },
        "mobile_money_users": {
            "value": mm_users,
            "year": mm_users_year,
            "prev": mm_users_prev,
            "prev_year": mm_users_prev_year,
            "growth_pct": _pct_growth(mm_users, mm_users_prev)
            if mm_users_prev is not None
            else None,
        },
        "n_events": n_events,
        "n_indicators": n_indicators,
        "ownership_series": own,
        "mm_account_series": mm,
    }


# ===========================================================================
# Plotly chart builders (Overview)
# ===========================================================================
def fig_inclusion_trend(own: pd.Series, mm: pd.Series) -> go.Figure:
    """Dual-axis / dual-line chart of account ownership and mobile-money account rate."""
    fig = go.Figure()
    if not own.empty:
        fig.add_trace(
            go.Scatter(
                x=own.index.astype(int),
                y=own.values,
                mode="lines+markers+text",
                name="Account ownership (%)",
                line=dict(color=COLOR_PRIMARY, width=3),
                marker=dict(size=9),
                text=[f"{v:.0f}%" for v in own.values],
                textposition="top center",
            )
        )
    if not mm.empty:
        fig.add_trace(
            go.Scatter(
                x=mm.index.astype(int),
                y=mm.values,
                mode="lines+markers+text",
                name="Mobile-money account rate (%)",
                line=dict(color=COLOR_ACCENT, width=3),
                marker=dict(size=9),
                text=[f"{v:.1f}%" for v in mm.values],
                textposition="bottom center",
            )
        )
    fig.update_layout(
        title="Overall Financial Inclusion Trend",
        xaxis_title="Year",
        yaxis_title="Adults (%)",
        template=PLOTLY_TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=60, b=40),
        height=420,
    )
    return fig


def fig_indicator_distribution(df: pd.DataFrame) -> go.Figure:
    """Bar chart of observation counts by pillar (indicator distribution)."""
    obs = df[df["record_type"] == "observation"].copy()
    counts = (
        obs["pillar"]
        .fillna("Unspecified")
        .value_counts()
        .rename_axis("Pillar")
        .reset_index(name="Records")
    )
    fig = px.bar(
        counts,
        x="Pillar",
        y="Records",
        text="Records",
        title="Indicator Distribution by Pillar",
        color_discrete_sequence=[COLOR_PRIMARY],
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        yaxis_title="Number of observation records",
        xaxis_title="Pillar",
        margin=dict(t=60, b=40),
        height=400,
        showlegend=False,
    )
    return fig


def fig_event_distribution(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of events by category."""
    events = df[df["record_type"] == "event"].copy()
    counts = (
        events["category"]
        .fillna("other")
        .value_counts()
        .rename_axis("Category")
        .reset_index(name="Events")
        .sort_values("Events")
    )
    fig = px.bar(
        counts,
        x="Events",
        y="Category",
        orientation="h",
        text="Events",
        title="Event Distribution by Category",
        color_discrete_sequence=[COLOR_GREEN],
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        xaxis_title="Number of events",
        yaxis_title="Event category",
        margin=dict(t=60, b=40, l=120),
        height=400,
        showlegend=False,
    )
    return fig


# ===========================================================================
# Historical Trends helpers
# ===========================================================================
# Catalog of chart-friendly indicators (code -> display metadata)
INDICATOR_CATALOG: dict[str, dict] = {
    "ACC_OWNERSHIP": {
        "label": "Account Ownership Rate",
        "unit": "%",
        "scale": 1.0,
        "group": "access",
    },
    "ACC_MM_ACCOUNT": {
        "label": "Mobile-Money Account Rate (Digital Payment Usage)",
        "unit": "%",
        "scale": 1.0,
        "group": "usage",
    },
    "USG_TELEBIRR_USERS": {
        "label": "Telebirr Registered Users",
        "unit": "millions",
        "scale": 1e6,
        "group": "mobile_money",
    },
    "USG_MPESA_USERS": {
        "label": "M-Pesa Registered Users",
        "unit": "millions",
        "scale": 1e6,
        "group": "mobile_money",
    },
    "USG_MPESA_ACTIVE": {
        "label": "M-Pesa 90-Day Active Users",
        "unit": "millions",
        "scale": 1e6,
        "group": "mobile_money",
    },
    "USG_ACTIVE_RATE": {
        "label": "Mobile Money Activity Rate",
        "unit": "%",
        "scale": 1.0,
        "group": "mobile_money",
    },
    "ACC_4G_COV": {
        "label": "4G Population Coverage",
        "unit": "%",
        "scale": 1.0,
        "group": "infrastructure",
    },
    "ACC_MOBILE_PEN": {
        "label": "Mobile Subscription Penetration",
        "unit": "%",
        "scale": 1.0,
        "group": "infrastructure",
    },
    "ACC_FAYDA": {
        "label": "Fayda Digital ID Enrollment",
        "unit": "millions",
        "scale": 1e6,
        "group": "infrastructure",
    },
    "USG_P2P_COUNT": {
        "label": "P2P Transaction Count",
        "unit": "millions",
        "scale": 1e6,
        "group": "usage",
    },
    "GEN_GAP_ACC": {
        "label": "Account Ownership Gender Gap",
        "unit": "pp",
        "scale": 1.0,
        "group": "access",
    },
}

LINE_COLORS = [
    COLOR_PRIMARY,
    COLOR_ACCENT,
    COLOR_GREEN,
    "#8B5E34",
    "#4A5568",
    "#2F855A",
    "#C05621",
    "#2B6CB0",
]

PLOTLY_CONFIG = {
    "scrollZoom": True,
    "displayModeBar": True,
    "modeBarButtonsToAdd": ["drawline", "eraseshape"],
    "toImageButtonOptions": {"format": "png", "filename": "fi_trend"},
}


def get_events(df: pd.DataFrame) -> pd.DataFrame:
    """Return event records with parsed dates, sorted chronologically."""
    events = df[df["record_type"] == "event"].copy()
    events["event_date"] = pd.to_datetime(events["observation_date"], errors="coerce")
    events["event_year"] = events["event_date"].dt.year
    events["short_label"] = events["indicator"].astype(str)
    return events.dropna(subset=["event_date"]).sort_values("event_date")


def filter_years(series: pd.Series, year_min: int, year_max: int) -> pd.Series:
    """Keep series points within an inclusive year window."""
    if series.empty:
        return series
    idx = series.index.astype(int)
    mask = (idx >= year_min) & (idx <= year_max)
    return series.loc[mask]


def _add_event_markers(
    fig: go.Figure,
    events: pd.DataFrame,
    year_min: int,
    year_max: int,
    y_max: float,
) -> None:
    """Overlay vertical event markers (and hover points) within the year window."""
    if events.empty or y_max is None:
        return
    in_range = events[
        (events["event_year"] >= year_min) & (events["event_year"] <= year_max)
    ]
    if in_range.empty:
        return

    # Discrete year axis: place markers at decimal years for month precision
    xs, texts, hovers = [], [], []
    for _, row in in_range.iterrows():
        d = row["event_date"]
        x = float(d.year) + (d.month - 1) / 12.0
        xs.append(x)
        texts.append(str(row["short_label"])[:28])
        hovers.append(
            f"<b>{row['indicator']}</b><br>"
            f"{d.strftime('%b %Y')}<br>"
            f"Category: {row.get('category', '')}"
        )

    fig.add_trace(
        go.Scatter(
            x=xs,
            y=[y_max * 0.98] * len(xs),
            mode="markers",
            name="Events",
            marker=dict(
                symbol="diamond",
                size=11,
                color="#B23A48",
                line=dict(width=1, color="white"),
            ),
            text=texts,
            hovertext=hovers,
            hoverinfo="text",
            showlegend=True,
        )
    )
    for x in xs:
        fig.add_vline(
            x=x,
            line_width=1,
            line_dash="dot",
            line_color="rgba(178,58,72,0.45)",
        )


def fig_trend_series(
    series_map: dict[str, pd.Series],
    title: str,
    y_title: str,
    events: pd.DataFrame | None = None,
    year_min: int | None = None,
    year_max: int | None = None,
    show_events: bool = True,
) -> go.Figure:
    """Multi-series line chart with optional event markers and zoom-ready layout."""
    fig = go.Figure()
    y_max = 0.0
    for i, (name, series) in enumerate(series_map.items()):
        if series is None or series.empty:
            continue
        s = series
        if year_min is not None and year_max is not None:
            s = filter_years(s, year_min, year_max)
        if s.empty:
            continue
        y_vals = list(s.values.astype(float))
        y_max = max(y_max, max(y_vals))
        fig.add_trace(
            go.Scatter(
                x=s.index.astype(int),
                y=y_vals,
                mode="lines+markers",
                name=name,
                line=dict(color=LINE_COLORS[i % len(LINE_COLORS)], width=2.8),
                marker=dict(size=8),
                hovertemplate="%{x}: %{y:.2f}<extra>" + name + "</extra>",
            )
        )

    if show_events and events is not None and year_min is not None and year_max is not None:
        _add_event_markers(fig, events, year_min, year_max, y_max if y_max > 0 else 1.0)

    fig.update_layout(
        title=title,
        xaxis_title="Year",
        yaxis_title=y_title,
        template=PLOTLY_TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=70, b=40),
        height=440,
        hovermode="x unified",
        # Enable box/scroll zoom via mode bar + drag
        dragmode="zoom",
        xaxis=dict(rangeslider=dict(visible=False)),
    )
    return fig


def fig_compare_indicators(
    df: pd.DataFrame,
    codes: list[str],
    year_min: int,
    year_max: int,
    events: pd.DataFrame,
    show_events: bool,
    normalize: bool,
) -> go.Figure:
    """Compare multiple indicators; optionally index each series to 100 at first point."""
    series_map: dict[str, pd.Series] = {}
    y_title = "Indexed (first year = 100)" if normalize else "Value (mixed units)"

    for code in codes:
        meta = INDICATOR_CATALOG.get(code, {"label": code, "scale": 1.0, "unit": ""})
        raw = series_for(df, code)
        s = filter_years(raw, year_min, year_max)
        if s.empty:
            continue
        scaled = s.astype(float) / float(meta.get("scale", 1.0))
        if normalize:
            base = float(scaled.iloc[0])
            scaled = (scaled / base * 100.0) if base else scaled * 0.0
            label = meta["label"]
        else:
            unit = meta.get("unit", "")
            label = f"{meta['label']} ({unit})" if unit else meta["label"]
        series_map[label] = scaled

    title = "Compare Indicators"
    if normalize:
        title += " (normalized)"
    return fig_trend_series(
        series_map,
        title=title,
        y_title=y_title,
        events=events,
        year_min=year_min,
        year_max=year_max,
        show_events=show_events,
    )


def _observation_year_bounds(df: pd.DataFrame) -> tuple[int, int]:
    """Min/max observation years in the national series."""
    obs = _national_observations(df)
    if obs.empty:
        return 2014, 2025
    return int(obs["year"].min()), int(obs["year"].max())


# ===========================================================================
# Forecast page helpers
# ===========================================================================
@st.cache_data(show_spinner="Loading forecast outputs…")
def load_forecast_tables(
    baseline_path: str | Path = BASELINE_FORECAST_CSV,
    event_path: str | Path = EVENT_AUG_FORECAST_CSV,
    bounds_path: str | Path = UNCERTAINTY_BOUNDS_CSV,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load baseline, event-augmented, and uncertainty-bound tables from reports/."""
    baseline = pd.read_csv(baseline_path)
    event_aug = pd.read_csv(event_path)
    bounds = pd.read_csv(bounds_path)
    return baseline, event_aug, bounds


def _forecast_slice(event_aug: pd.DataFrame, indicator_substr: str) -> pd.DataFrame:
    """Rows for one indicator family from the event-augmented comparison table."""
    mask = event_aug["Indicator"].astype(str).str.contains(indicator_substr, case=False)
    return event_aug.loc[mask].sort_values("Year").reset_index(drop=True)


def _bounds_slice(bounds: pd.DataFrame, indicator_substr: str) -> pd.DataFrame:
    """Uncertainty bounds for one indicator family."""
    mask = bounds["Indicator"].astype(str).str.contains(indicator_substr, case=False)
    return bounds.loc[mask].sort_values("Year").reset_index(drop=True)


def fig_forecast_comparison(
    hist: pd.Series,
    baseline: dict[int, float],
    event_aug: dict[int, float],
    ci_low: dict[int, float],
    ci_high: dict[int, float],
    title: str,
    y_title: str,
) -> go.Figure:
    """Historical path + baseline + event-augmented forecasts with CI band."""
    fig = go.Figure()
    hist = hist.dropna().sort_index()
    hist_years = [int(y) for y in hist.index]
    hist_vals = [float(v) for v in hist.values]

    if hist_years:
        fig.add_trace(
            go.Scatter(
                x=hist_years,
                y=hist_vals,
                mode="lines+markers",
                name="Historical (observed)",
                line=dict(color=COLOR_PRIMARY, width=3),
                marker=dict(size=9),
            )
        )
        last_x, last_y = hist_years[-1], hist_vals[-1]
    else:
        last_x, last_y = 2024, None

    fut = list(FUTURE_YEARS)
    base_y = [baseline[y] for y in fut]
    aug_y = [event_aug[y] for y in fut]
    lo_y = [ci_low[y] for y in fut]
    hi_y = [ci_high[y] for y in fut]

    # Confidence / uncertainty band (connect from last actual)
    if last_y is not None:
        band_x = [last_x] + fut
        fig.add_trace(
            go.Scatter(
                x=band_x + band_x[::-1],
                y=[last_y] + hi_y + ([last_y] + lo_y)[::-1],
                fill="toself",
                fillcolor="rgba(226, 149, 120, 0.22)",
                line=dict(color="rgba(255,255,255,0)"),
                hoverinfo="skip",
                name="Confidence interval (scenario envelope)",
                showlegend=True,
            )
        )

    # Baseline forecast
    bx = ([last_x] + fut) if last_y is not None else fut
    by = ([last_y] + base_y) if last_y is not None else base_y
    fig.add_trace(
        go.Scatter(
            x=bx,
            y=by,
            mode="lines+markers",
            name="Baseline forecast",
            line=dict(color=COLOR_ACCENT, width=2.6, dash="dash"),
            marker=dict(size=9, symbol="square"),
        )
    )

    # Event-augmented forecast
    ay = ([last_y] + aug_y) if last_y is not None else aug_y
    fig.add_trace(
        go.Scatter(
            x=bx,
            y=ay,
            mode="lines+markers",
            name="Event-augmented forecast",
            line=dict(color=COLOR_GREEN, width=3),
            marker=dict(size=10, symbol="triangle-up"),
        )
    )

    # Divider between history and forecast
    if last_x is not None:
        fig.add_vline(
            x=last_x + 0.5,
            line_width=1.2,
            line_dash="dot",
            line_color=COLOR_GREY,
        )

    fig.update_layout(
        title=title,
        xaxis_title="Year",
        yaxis_title=y_title,
        template=PLOTLY_TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=70, b=40),
        height=460,
        hovermode="x unified",
        dragmode="zoom",
    )
    fig.update_xaxes(tickmode="linear", dtick=1)
    return fig


def _year_dict(frame: pd.DataFrame, year_col: str, value_col: str) -> dict[int, float]:
    """Build {year: value} from a forecast table slice."""
    out: dict[int, float] = {}
    for _, row in frame.iterrows():
        out[int(row[year_col])] = float(row[value_col])
    return out


# ===========================================================================
# Scenario page helpers
# ===========================================================================
@st.cache_data(show_spinner="Loading scenario outputs…")
def load_scenario_tables(
    forecast_path: str | Path = SCENARIO_FORECAST_CSV,
    summary_path: str | Path = SCENARIO_SUMMARY_CSV,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load scenario forecast comparison and assumption summary tables."""
    forecasts = pd.read_csv(forecast_path)
    summary = pd.read_csv(summary_path)
    return forecasts, summary


def _scenario_indicator_frame(
    forecasts: pd.DataFrame, indicator_substr: str
) -> pd.DataFrame:
    """Wide-ish long frame for one indicator across scenarios."""
    mask = forecasts["Indicator"].astype(str).str.contains(indicator_substr, case=False)
    return forecasts.loc[mask].copy()


def _scenario_path(
    forecasts: pd.DataFrame, indicator_substr: str, scenario_name: str
) -> dict[int, float]:
    """{year: value} for one indicator and scenario."""
    sub = _scenario_indicator_frame(forecasts, indicator_substr)
    sub = sub[sub["Scenario"] == scenario_name]
    if sub.empty:
        return {}
    row = sub.iloc[0]
    return {y: float(row[str(y)]) for y in FUTURE_YEARS}


def _growth_table(
    actual_2024: float, path: dict[int, float]
) -> pd.DataFrame:
    """Growth rates from 2024 actual and year-over-year within the forecast."""
    rows = []
    prev = actual_2024
    for y in FUTURE_YEARS:
        val = path[y]
        vs_2024 = (val - actual_2024) / actual_2024 * 100.0 if actual_2024 else None
        yoy = (val - prev) / prev * 100.0 if prev else None
        rows.append(
            {
                "Year": y,
                "Forecast (%)": round(val, 1),
                "vs 2024 (pp)": round(val - actual_2024, 1),
                "vs 2024 (%)": round(vs_2024, 1) if vs_2024 is not None else None,
                "YoY (%)": round(yoy, 1) if yoy is not None else None,
            }
        )
        prev = val
    return pd.DataFrame(rows)


def fig_selected_scenario(
    hist: pd.Series,
    selected_path: dict[int, float],
    selected_name: str,
    all_paths: dict[str, dict[int, float]],
    title: str,
    y_title: str,
) -> go.Figure:
    """Selected scenario with CI envelope (Optimistic-Pessimistic) and faint peers."""
    fig = go.Figure()
    hist = hist.dropna().sort_index()
    hist_years = [int(y) for y in hist.index]
    hist_vals = [float(v) for v in hist.values]
    last_x = hist_years[-1] if hist_years else 2024
    last_y = hist_vals[-1] if hist_vals else None

    if hist_years:
        fig.add_trace(
            go.Scatter(
                x=hist_years,
                y=hist_vals,
                mode="lines+markers",
                name="Historical",
                line=dict(color=COLOR_PRIMARY, width=3),
                marker=dict(size=8),
            )
        )

    fut = list(FUTURE_YEARS)
    lo = [all_paths["Pessimistic"][y] for y in fut]
    hi = [all_paths["Optimistic"][y] for y in fut]
    if last_y is not None:
        band_x = [last_x] + fut
        fig.add_trace(
            go.Scatter(
                x=band_x + band_x[::-1],
                y=[last_y] + hi + ([last_y] + lo)[::-1],
                fill="toself",
                fillcolor="rgba(107, 114, 128, 0.15)",
                line=dict(color="rgba(255,255,255,0)"),
                hoverinfo="skip",
                name="Confidence interval (Opt–Pes envelope)",
            )
        )

    # Other scenarios (faint)
    for name, path in all_paths.items():
        if name == selected_name:
            continue
        xs = ([last_x] + fut) if last_y is not None else fut
        ys = ([last_y] + [path[y] for y in fut]) if last_y is not None else [
            path[y] for y in fut
        ]
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines+markers",
                name=name,
                line=dict(color=SCENARIO_COLORS.get(name, COLOR_GREY), width=1.6, dash="dot"),
                marker=dict(size=6),
                opacity=0.45,
            )
        )

    # Selected scenario (emphasized)
    xs = ([last_x] + fut) if last_y is not None else fut
    ys = ([last_y] + [selected_path[y] for y in fut]) if last_y is not None else [
        selected_path[y] for y in fut
    ]
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines+markers+text",
            name=f"Selected: {selected_name}",
            line=dict(color=SCENARIO_COLORS.get(selected_name, COLOR_ACCENT), width=3.4),
            marker=dict(size=11),
            text=[""] + [f"{selected_path[y]:.1f}" for y in fut]
            if last_y is not None
            else [f"{selected_path[y]:.1f}" for y in fut],
            textposition="top center",
        )
    )

    if last_x is not None:
        fig.add_vline(
            x=last_x + 0.5,
            line_width=1.2,
            line_dash="dot",
            line_color=COLOR_GREY,
        )

    fig.update_layout(
        title=title,
        xaxis_title="Year",
        yaxis_title=y_title,
        template=PLOTLY_TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=70, b=40),
        height=440,
        hovermode="x unified",
        dragmode="zoom",
    )
    fig.update_xaxes(tickmode="linear", dtick=1)
    return fig


def fig_all_scenarios(
    hist: pd.Series,
    all_paths: dict[str, dict[int, float]],
    title: str,
    y_title: str,
) -> go.Figure:
    """Comparison chart with all three scenarios on one figure."""
    fig = go.Figure()
    hist = hist.dropna().sort_index()
    hist_years = [int(y) for y in hist.index]
    hist_vals = [float(v) for v in hist.values]
    last_x = hist_years[-1] if hist_years else 2024
    last_y = hist_vals[-1] if hist_vals else None

    if hist_years:
        fig.add_trace(
            go.Scatter(
                x=hist_years,
                y=hist_vals,
                mode="lines+markers",
                name="Historical",
                line=dict(color=COLOR_PRIMARY, width=3),
                marker=dict(size=8),
            )
        )

    fut = list(FUTURE_YEARS)
    order = ["Optimistic", "Base Case", "Pessimistic"]
    styles = {
        "Optimistic": dict(dash="dot", symbol="triangle-up"),
        "Base Case": dict(dash="dash", symbol="square"),
        "Pessimistic": dict(dash="dot", symbol="diamond"),
    }
    for name in order:
        path = all_paths[name]
        xs = ([last_x] + fut) if last_y is not None else fut
        ys = ([last_y] + [path[y] for y in fut]) if last_y is not None else [
            path[y] for y in fut
        ]
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines+markers",
                name=name,
                line=dict(
                    color=SCENARIO_COLORS[name],
                    width=2.8,
                    dash=styles[name]["dash"],
                ),
                marker=dict(size=9, symbol=styles[name]["symbol"]),
            )
        )

    if last_x is not None:
        fig.add_vline(
            x=last_x + 0.5,
            line_width=1.2,
            line_dash="dot",
            line_color=COLOR_GREY,
        )

    fig.update_layout(
        title=title,
        xaxis_title="Year",
        yaxis_title=y_title,
        template=PLOTLY_TEMPLATE,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=70, b=40),
        height=440,
        hovermode="x unified",
        dragmode="zoom",
    )
    fig.update_xaxes(tickmode="linear", dtick=1)
    return fig


# ===========================================================================
# Layout helpers
# ===========================================================================
def sidebar() -> str:
    """Render the sidebar and return the selected page name."""
    with st.sidebar:
        st.title("Navigation")
        st.caption("Ethiopia Financial Inclusion Forecast")
        st.markdown("---")

        page = st.radio(
            "Go to",
            options=NAV_PAGES,
            index=0,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown(
            """
            **Data source**  
            `data/processed/ethiopia_fi_enriched.xlsx`

            **Stakeholder report**  
            `reports/final_report.html`
            """
        )
        st.caption("Week 11 · Financial Inclusion Forecasting")

    return page


def render_footer() -> None:
    """Render a clean footer at the bottom of the main area."""
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #6b7280; font-size: 0.85rem; padding: 0.5rem 0 1rem 0;">
            Ethiopia Financial Inclusion Forecasting &nbsp;·&nbsp;
            Interactive dashboard &nbsp;·&nbsp;
            Built with Streamlit
        </div>
        """,
        unsafe_allow_html=True,
    )


def _metric_growth_delta(growth_pct: float | None, prev_year: int | None) -> str | None:
    """Format a Streamlit metric delta string from percentage growth."""
    if growth_pct is None:
        return None
    label = f"{growth_pct:+.1f}%"
    if prev_year is not None:
        label += f" vs {prev_year}"
    return label


# ===========================================================================
# Download / export helpers
# ===========================================================================
def _clean_column_name(name: object) -> str:
    """Normalise a column label for CSV export (readable, file-safe)."""
    text = str(name).strip()
    text = text.replace("%", "pct").replace("→", "to").replace("–", "-").replace("—", "-")
    text = text.replace("/", "_").replace("(", "").replace(")", "")
    text = "_".join(text.split())
    while "__" in text:
        text = text.replace("__", "_")
    return text.strip("_")


def _format_export_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with clean column names and rounded numeric values."""
    out = df.copy()
    out.columns = [_clean_column_name(c) for c in out.columns]
    for col in out.columns:
        if pd.api.types.is_float_dtype(out[col]):
            out[col] = out[col].round(4)
    # Replace NaN with empty for cleaner CSV
    out = out.where(pd.notnull(out), "")
    return out


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Encode a DataFrame as UTF-8 CSV bytes with clean formatting."""
    clean = _format_export_frame(df)
    return clean.to_csv(index=False).encode("utf-8")


def build_forecast_export_table() -> pd.DataFrame:
    """Combine baseline and event-augmented forecast tables for download."""
    baseline, event_aug, bounds = load_forecast_tables()
    # Prefer the detailed year-level event-augmented comparison as the core forecast table
    export = event_aug.copy()
    export.insert(0, "table", "event_augmented_vs_baseline")
    # Attach baseline model summary as additional rows with aligned columns where possible
    base_rows = baseline.copy()
    base_rows.insert(0, "table", "baseline_model_summary")
    # Bounds as a third block
    bound_rows = bounds.copy()
    bound_rows.insert(0, "table", "uncertainty_bounds")
    combined = pd.concat([export, base_rows, bound_rows], ignore_index=True, sort=False)
    return combined


def build_metrics_export_table(df: pd.DataFrame) -> pd.DataFrame:
    """Build a tidy table of key dashboard KPIs for download."""
    kpis = compute_overview_kpis(df)
    rows = [
        {
            "metric": "account_ownership_pct",
            "value": kpis["ownership"]["value"],
            "year": kpis["ownership"]["year"],
            "previous_value": kpis["ownership"]["prev"],
            "previous_year": kpis["ownership"]["prev_year"],
            "growth_pct": kpis["ownership"]["growth_pct"],
            "unit": "percent_of_adults",
        },
        {
            "metric": "digital_payment_usage_pct",
            "value": kpis["digital_payment"]["value"],
            "year": kpis["digital_payment"]["year"],
            "previous_value": kpis["digital_payment"]["prev"],
            "previous_year": kpis["digital_payment"]["prev_year"],
            "growth_pct": kpis["digital_payment"]["growth_pct"],
            "unit": "percent_of_adults_mm_account",
        },
        {
            "metric": "mobile_money_registered_users",
            "value": kpis["mobile_money_users"]["value"],
            "year": kpis["mobile_money_users"]["year"],
            "previous_value": kpis["mobile_money_users"]["prev"],
            "previous_year": kpis["mobile_money_users"]["prev_year"],
            "growth_pct": kpis["mobile_money_users"]["growth_pct"],
            "unit": "registered_users",
        },
        {
            "metric": "recorded_events",
            "value": kpis["n_events"],
            "year": "",
            "previous_value": "",
            "previous_year": "",
            "growth_pct": "",
            "unit": "count",
        },
        {
            "metric": "indicators_tracked",
            "value": kpis["n_indicators"],
            "year": "",
            "previous_value": "",
            "previous_year": "",
            "growth_pct": "",
            "unit": "count",
        },
    ]

    # Add Base Case forecast endpoints when available
    try:
        _, event_aug, _ = load_forecast_tables()
        for _, r in event_aug.iterrows():
            rows.append(
                {
                    "metric": f"forecast_{_clean_column_name(r['Indicator'])}_{int(r['Year'])}",
                    "value": r["Event-augmented"],
                    "year": int(r["Year"]),
                    "previous_value": r["Baseline"],
                    "previous_year": "baseline",
                    "growth_pct": r["Difference (aug - base)"],
                    "unit": "percent_event_augmented",
                }
            )
    except FileNotFoundError:
        pass

    return pd.DataFrame(rows)


def build_enriched_export_table(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare the enriched dataset for CSV download (all records)."""
    return df.copy()


def downloads_panel(df: pd.DataFrame) -> None:
    """Render Streamlit download buttons for forecast, dataset, and metrics CSVs."""
    st.markdown("---")
    st.subheader("Downloads")
    st.caption(
        "Export clean CSV files for offline use. Column names are normalised; "
        "numeric values are rounded where appropriate."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        try:
            forecast_df = build_forecast_export_table()
            forecast_bytes = dataframe_to_csv_bytes(forecast_df)
            ready = True
        except FileNotFoundError:
            forecast_bytes = b""
            ready = False
            st.warning("Forecast CSVs not found in reports/.")

        if ready:
            clicked = st.download_button(
                label="Download forecast table (CSV)",
                data=forecast_bytes,
                file_name="ethiopia_fi_forecast_table.csv",
                mime="text/csv",
                key="dl_forecast_csv",
                help="Baseline, event-augmented, and uncertainty-bound forecasts.",
            )
            if clicked:
                st.success("Forecast table ready — download started successfully.")

    with col2:
        enriched_bytes = dataframe_to_csv_bytes(build_enriched_export_table(df))
        clicked = st.download_button(
            label="Download enriched dataset (CSV)",
            data=enriched_bytes,
            file_name="ethiopia_fi_enriched_dataset.csv",
            mime="text/csv",
            key="dl_enriched_csv",
            help="Full enriched unified dataset (observations, events, impact links).",
        )
        if clicked:
            st.success("Enriched dataset ready — download started successfully.")

    with col3:
        metrics_bytes = dataframe_to_csv_bytes(build_metrics_export_table(df))
        clicked = st.download_button(
            label="Download key metrics (CSV)",
            data=metrics_bytes,
            file_name="ethiopia_fi_dashboard_metrics.csv",
            mime="text/csv",
            key="dl_metrics_csv",
            help="Overview KPIs and key event-augmented forecast points.",
        )
        if clicked:
            st.success("Key metrics ready — download started successfully.")


# ===========================================================================
# Pages
# ===========================================================================
def overview_page(df: pd.DataFrame) -> None:
    """Overview — executive KPI summary and high-level Plotly charts."""
    st.header("Overview")
    st.markdown(
        """
        **Executive summary for policymakers.** Ethiopia's financial-inclusion landscape has
        shifted rapidly since 2021: a competitive mobile-money market, national digital-ID
        rollout, and new payment rails. This page summarises the **latest observed levels**,
        recent growth, and the structure of the evidence base used for forecasting.
        """
    )

    kpis = compute_overview_kpis(df)

    # ----- KPI metric cards -----
    st.subheader("Key performance indicators")
    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        own = kpis["ownership"]
        if own["value"] is not None:
            st.metric(
                label=f"Account Ownership ({own['year']})",
                value=f"{own['value']:.0f}%",
                delta=_metric_growth_delta(own["growth_pct"], own["prev_year"]),
                help="Share of adults with an account (World Bank Findex / national series).",
            )
        else:
            st.metric("Account Ownership", "N/A")

    with c2:
        dig = kpis["digital_payment"]
        if dig["value"] is not None:
            st.metric(
                label=f"Digital Payment Usage ({dig['year']})",
                value=f"{dig['value']:.1f}%",
                delta=_metric_growth_delta(dig["growth_pct"], dig["prev_year"]),
                help=(
                    "Proxy: adults with a mobile-money account (ACC_MM_ACCOUNT). "
                    "Best available %-rate measure of digital payment adoption."
                ),
            )
        else:
            st.metric("Digital Payment Usage", "N/A")

    with c3:
        mm = kpis["mobile_money_users"]
        if mm["value"] is not None:
            st.metric(
                label=f"Mobile Money Accounts ({mm['year']})",
                value=f"{mm['value'] / 1e6:.1f}M",
                delta=_metric_growth_delta(mm["growth_pct"], mm["prev_year"]),
                help=(
                    "Combined Telebirr + M-Pesa registered users (operator counts). "
                    "Registrations overstate unique active customers."
                ),
            )
        else:
            st.metric("Mobile Money Accounts", "N/A")

    with c4:
        st.metric(
            label="Recorded Events",
            value=f"{kpis['n_events']}",
            help="National product, policy, infrastructure and market events in the dataset.",
        )

    with c5:
        st.metric(
            label="Indicators Tracked",
            value=f"{kpis['n_indicators']}",
            help="Distinct observation indicator codes (national series).",
        )

    st.markdown(
        """
        **Why these metrics matter.** Account ownership is the headline Access KPI and the
        closest measure of *who is formally included*. Digital payment usage (mobile-money
        account rate) shows how far digital rails have penetrated the adult population.
        Registered mobile-money accounts signal market scale but should be read cautiously —
        they grow faster than unique active users. Event and indicator counts show whether
        the evidence base is broad enough to support event-aware forecasts.
        """
    )

    # ----- Charts -----
    st.subheader("Inclusion trend and evidence structure")
    st.plotly_chart(
        fig_inclusion_trend(kpis["ownership_series"], kpis["mm_account_series"]),
        use_container_width=True,
    )
    st.caption(
        "Account ownership rose from 22% (2014) to 49% (2024) but growth has decelerated. "
        "Mobile-money account rates roughly doubled between 2021 and 2024 — progress is "
        "currently stronger on digital adoption than on expanding the unbanked frontier."
    )

    left, right = st.columns(2)
    with left:
        st.plotly_chart(fig_indicator_distribution(df), use_container_width=True)
        st.caption(
            "Observation records concentrate in **Usage** and **Access**, with thinner "
            "coverage of Gender and Affordability — a reminder that equity and cost "
            "dimensions are under-measured."
        )
    with right:
        st.plotly_chart(fig_event_distribution(df), use_container_width=True)
        st.caption(
            "Events span product launches, infrastructure, policy and regulation — the "
            "catalytic shocks that shaped Ethiopia's digital-finance market since 2021."
        )

    # ----- Policymaker takeaway -----
    st.subheader("Policy takeaway")
    st.success(
        "Ethiopia has crossed majority-adjacent account ownership (~49%) while digital "
        "rails are still reaching a minority of adults via mobile-money accounts (~9.5%). "
        "The strategic implication: **protect and deepen Usage**, while targeting Access "
        "gains through identity (Fayda), interoperability, and last-mile outreach — not "
        "registration campaigns alone."
    )


def trends_page(df: pd.DataFrame) -> None:
    """Historical Trends — interactive time series with filters and event markers."""
    st.header("Historical Trends")
    st.markdown(
        """
        Explore how Access, digital usage, mobile money, and infrastructure have evolved.
        Use the controls to narrow the **year range**, choose indicators to **compare**,
        toggle **event markers**, and **zoom** (scroll or box-select on any chart; double-click
        to reset).
        """
    )

    events = get_events(df)
    y_lo, y_hi = _observation_year_bounds(df)

    # ----- Interactive controls -----
    st.subheader("Controls")
    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        year_range = st.slider(
            "Date range (years)",
            min_value=y_lo,
            max_value=y_hi,
            value=(y_lo, y_hi),
            help="Filter all trend charts to this inclusive year window.",
        )
    year_min, year_max = int(year_range[0]), int(year_range[1])

    compare_options = {
        f"{meta['label']} [{code}]": code for code, meta in INDICATOR_CATALOG.items()
    }
    default_compare = [
        "Account Ownership Rate [ACC_OWNERSHIP]",
        "Mobile-Money Account Rate (Digital Payment Usage) [ACC_MM_ACCOUNT]",
    ]
    with c2:
        selected_labels = st.multiselect(
            "Indicator selector (comparison chart)",
            options=list(compare_options.keys()),
            default=[lbl for lbl in default_compare if lbl in compare_options],
            help="Select one or more indicators to overlay in the comparison chart.",
        )
    with c3:
        show_events = st.checkbox("Show event markers", value=True)
        normalize = st.checkbox(
            "Normalize comparison",
            value=False,
            help="Index each series to 100 at its first point in range (better for mixed units).",
        )

    selected_codes = [compare_options[lbl] for lbl in selected_labels]

    st.caption(
        f"Window: **{year_min}–{year_max}** · "
        f"Events in window: "
        f"**{int(((events['event_year'] >= year_min) & (events['event_year'] <= year_max)).sum())}** · "
        "Zoom: scroll or drag on a chart; double-click to reset axes."
    )

    # ----- Account Ownership -----
    st.subheader("Account Ownership over time")
    own = filter_years(series_for(df, "ACC_OWNERSHIP"), year_min, year_max)
    st.plotly_chart(
        fig_trend_series(
            {"Account ownership (%)": own},
            title="Account Ownership Rate",
            y_title="Adults with an account (%)",
            events=events,
            year_min=year_min,
            year_max=year_max,
            show_events=show_events,
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.markdown(
        """
        **Observed trend.** Ownership climbed from **22% (2014)** to **49% (2024)**, with clear
        **deceleration** in the latest Findex window (+3 pp from 2021–2024 versus +11 pp in
        2017–2021). Event markers (Telebirr, Safaricom, M-Pesa, Fayda) sit in a period when
        Access gains slowed even as the digital market expanded — inclusion of the *unbanked*
        remains harder than growing wallets among the already included.
        """
    )

    # ----- Digital Payment Usage -----
    st.subheader("Digital Payment Usage over time")
    mm_rate = filter_years(series_for(df, "ACC_MM_ACCOUNT"), year_min, year_max)
    st.plotly_chart(
        fig_trend_series(
            {"Mobile-money account rate (%)": mm_rate},
            title="Digital Payment Usage (Mobile-Money Account Rate)",
            y_title="Adults with a mobile-money account (%)",
            events=events,
            year_min=year_min,
            year_max=year_max,
            show_events=show_events,
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.markdown(
        """
        **Observed trend.** The mobile-money account rate (best %-proxy for digital payment
        adoption) roughly **doubled** from **4.7% (2021)** to **9.45% (2024)**. Growth
        coincides with Telebirr scale-up and M-Pesa's market entry. Absolute P2P volumes are
        available in the **comparison** chart below if you want to overlay transaction counts.
        Usage is growing faster than headline Access.
        """
    )

    # ----- Mobile Money Accounts -----
    st.subheader("Mobile Money Accounts")
    telebirr = filter_years(series_for(df, "USG_TELEBIRR_USERS"), year_min, year_max) / 1e6
    mpesa = filter_years(series_for(df, "USG_MPESA_USERS"), year_min, year_max) / 1e6
    active = filter_years(series_for(df, "USG_MPESA_ACTIVE"), year_min, year_max) / 1e6
    mm_map = {
        "Telebirr registered (M)": telebirr,
        "M-Pesa registered (M)": mpesa,
    }
    if not active.empty:
        mm_map["M-Pesa 90-day active (M)"] = active
    st.plotly_chart(
        fig_trend_series(
            mm_map,
            title="Mobile Money Registered (and Active) Users",
            y_title="Users (millions)",
            events=events,
            year_min=year_min,
            year_max=year_max,
            show_events=show_events,
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.markdown(
        """
        **Observed trend.** Telebirr scaled from ~**21M (2022)** to ~**55M (2025)** registered
        users; M-Pesa grew from ~**3M (2023)** to ~**17M (2025)** after its launch marker.
        Where shown, active users sit well below registrations — a reminder that **registered
        accounts overstate unique active inclusion**. Markers for Telebirr and M-Pesa launches
        align with the start of each growth curve.
        """
    )

    # ----- Infrastructure -----
    st.subheader("Infrastructure indicators")
    cov4g = filter_years(series_for(df, "ACC_4G_COV"), year_min, year_max)
    mpen = filter_years(series_for(df, "ACC_MOBILE_PEN"), year_min, year_max)
    fayda = filter_years(series_for(df, "ACC_FAYDA"), year_min, year_max) / 1e6

    infra_left, infra_right = st.columns(2)
    with infra_left:
        st.plotly_chart(
            fig_trend_series(
                {
                    "4G population coverage (%)": cov4g,
                    "Mobile subscription penetration (%)": mpen,
                },
                title="Network Coverage & Penetration",
                y_title="Population / subscriptions (%)",
                events=events,
                year_min=year_min,
                year_max=year_max,
                show_events=show_events,
            ),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )
    with infra_right:
        st.plotly_chart(
            fig_trend_series(
                {"Fayda enrollment (millions)": fayda},
                title="Fayda Digital ID Enrollment",
                y_title="People enrolled (millions)",
                events=events,
                year_min=year_min,
                year_max=year_max,
                show_events=show_events,
            ),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )
    st.markdown(
        """
        **Observed trend.** **4G coverage** rose steeply (~**38% → 71%**, 2023–2025), tracking
        the competitive network build-out after Safaricom's entry. **Fayda** enrollment is
        climbing from a near-zero 2024 base (long-lag Access enabler). Mobile penetration is
        sparsely observed (often a single recent point). Infrastructure is the leading rail
        for future Access/Usage gains, but several series remain short.
        """
    )

    # ----- Multi-indicator comparison -----
    st.subheader("Compare multiple indicators")
    if not selected_codes:
        st.info("Select at least one indicator above to build a comparison chart.")
    else:
        st.plotly_chart(
            fig_compare_indicators(
                df,
                selected_codes,
                year_min,
                year_max,
                events,
                show_events,
                normalize,
            ),
            use_container_width=True,
            config=PLOTLY_CONFIG,
        )
        st.markdown(
            """
            **How to read this chart.** Overlay any catalog indicators within the selected
            year window. Enable **Normalize** when mixing %-rates with user counts so each
            series starts at 100. Event diamonds mark national shocks; zoom to inspect
            local behaviour around launches and policy dates.
            """
        )


def forecast_page(df: pd.DataFrame) -> None:
    """Forecasts — baseline vs event-augmented paths with CI bands and tables."""
    st.header("Forecasts")
    st.markdown(
        """
        Projections for **2025–2027** from the forecasting notebook: a **linear baseline**
        (history only) versus an **event-augmented** path that adds residual association-matrix
        impacts (mainly Fayda and IMF) after documented lags. Shaded bands are the
        Optimistic–Pessimistic **confidence / uncertainty envelope** around the planning path.
        """
    )

    try:
        baseline_tbl, event_tbl, bounds_tbl = load_forecast_tables()
    except FileNotFoundError as exc:
        st.error(
            f"Forecast outputs not found in `reports/`. "
            f"Run `notebooks/04_forecasting.ipynb` first.\n\n{exc}"
        )
        return

    own_hist = series_for(df, "ACC_OWNERSHIP")
    mm_hist = series_for(df, "ACC_MM_ACCOUNT")

    own_fc = _forecast_slice(event_tbl, "Account Ownership")
    mm_fc = _forecast_slice(event_tbl, "Mobile-Money")
    own_bounds = _bounds_slice(bounds_tbl, "Account Ownership")
    mm_bounds = _bounds_slice(bounds_tbl, "Mobile-Money")

    own_base = _year_dict(own_fc, "Year", "Baseline")
    own_aug = _year_dict(own_fc, "Year", "Event-augmented")
    own_lo = _year_dict(own_bounds, "Year", "Lower (Pessimistic)")
    own_hi = _year_dict(own_bounds, "Year", "Upper (Optimistic)")

    mm_base = _year_dict(mm_fc, "Year", "Baseline")
    mm_aug = _year_dict(mm_fc, "Year", "Event-augmented")
    mm_lo = _year_dict(mm_bounds, "Year", "Lower (Pessimistic)")
    mm_hi = _year_dict(mm_bounds, "Year", "Upper (Optimistic)")

    focus = st.radio(
        "Summary cards show",
        options=["Event-augmented forecast", "Baseline forecast"],
        horizontal=True,
        help="Charts always show both paths; cards highlight one for quick reading.",
    )
    card_src = own_aug if focus.startswith("Event") else own_base
    card_src_mm = mm_aug if focus.startswith("Event") else mm_base
    card_label = "Event-augmented" if focus.startswith("Event") else "Baseline"

    # ----- Summary cards -----
    st.subheader(f"Projected values ({card_label})")
    y25, y26, y27 = st.columns(3)
    with y25:
        st.metric("Projected 2025 — Ownership", f"{card_src.get(2025, float('nan')):.1f}%")
        st.metric("Projected 2025 — Usage", f"{card_src_mm.get(2025, float('nan')):.1f}%")
    with y26:
        st.metric("Projected 2026 — Ownership", f"{card_src.get(2026, float('nan')):.1f}%")
        st.metric("Projected 2026 — Usage", f"{card_src_mm.get(2026, float('nan')):.1f}%")
    with y27:
        st.metric("Projected 2027 — Ownership", f"{card_src.get(2027, float('nan')):.1f}%")
        st.metric("Projected 2027 — Usage", f"{card_src_mm.get(2027, float('nan')):.1f}%")

    # ----- Account Ownership chart + table -----
    st.subheader("Account Ownership")
    st.plotly_chart(
        fig_forecast_comparison(
            own_hist,
            own_base,
            own_aug,
            own_lo,
            own_hi,
            title="Account Ownership: Baseline vs Event-Augmented Forecast",
            y_title="Adults with an account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.dataframe(
        own_fc[
            [
                "Year",
                "Last actual (2024)",
                "Baseline",
                "Event uplift (pp)",
                "Event-augmented",
                "Difference (aug - base)",
            ]
        ].round(1),
        use_container_width=True,
        hide_index=True,
    )
    if not own_bounds.empty:
        st.caption("Confidence interval bounds (scenario envelope)")
        st.dataframe(
            own_bounds[
                [
                    "Year",
                    "Lower (Pessimistic)",
                    "Base Case (central)",
                    "Upper (Optimistic)",
                    "Range width (pp)",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
    st.markdown(
        """
        **Business interpretation.** The baseline continues the historical linear climb toward
        roughly **60% by 2027**. The event-augmented path matches the baseline in **2025**, then
        steps up in **2026** (+13 pp residual from Fayda and the IMF facility), reaching the
        low-**70%s** by 2027. The shaded band widens over time: Access outcomes depend heavily
        on whether digital-ID and policy channels convert into *newly banked* adults — treat
        the 2026 step as contingent upside, not a guarantee.
        """
    )

    # ----- Digital Payment Usage chart + table -----
    st.subheader("Digital Payment Usage")
    st.plotly_chart(
        fig_forecast_comparison(
            mm_hist,
            mm_base,
            mm_aug,
            mm_lo,
            mm_hi,
            title="Digital Payment Usage (MM Account Rate): Baseline vs Event-Augmented",
            y_title="Adults with a mobile-money account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.dataframe(
        mm_fc[
            [
                "Year",
                "Last actual (2024)",
                "Baseline",
                "Event uplift (pp)",
                "Event-augmented",
                "Difference (aug - base)",
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True,
    )
    if not mm_bounds.empty:
        st.caption("Confidence interval bounds (scenario envelope)")
        st.dataframe(
            mm_bounds[
                [
                    "Year",
                    "Lower (Pessimistic)",
                    "Base Case (central)",
                    "Upper (Optimistic)",
                    "Range width (pp)",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )
    st.markdown(
        """
        **Business interpretation.** Baseline usage grows steadily into the mid-teens by 2027.
        Event augmentation adds Fayda's residual **+8 pp from 2026**, lifting the path into the
        low-**20%s**. Even then, mobile-money accounts remain a **minority** of adults — so
        digital-payment goals should emphasise active adoption and interoperability, not only
        registration tallies. Uncertainty is material because the historical series has only
        two points.
        """
    )

    # ----- Combined reference table -----
    st.subheader("Forecast summary table")
    st.dataframe(baseline_tbl, use_container_width=True, hide_index=True)
    st.caption(
        "Baseline model summary from `reports/baseline_forecast_summary.csv` "
        "(linear trend; event effects excluded)."
    )


def scenario_page(df: pd.DataFrame) -> None:
    """Scenarios — interactive Optimistic / Base / Pessimistic analysis."""
    st.header("Scenario Analysis")
    st.markdown(
        """
        Choose a planning scenario to update the charts. The shaded band is always the
        full **Optimistic–Pessimistic confidence envelope**; the selected path is emphasized.
        """
    )

    try:
        scen_fc, scen_sum = load_scenario_tables()
    except FileNotFoundError as exc:
        st.error(
            f"Scenario outputs not found in `reports/`. "
            f"Run `notebooks/04_forecasting.ipynb` first.\n\n{exc}"
        )
        return

    # ----- Scenario selector -----
    ui_choice = st.radio(
        "Select scenario",
        options=list(SCENARIO_UI_MAP.keys()),
        index=1,
        horizontal=True,
        help="Base is the reference planning case (event-augmented path).",
    )
    scenario_name = SCENARIO_UI_MAP[ui_choice]

    own_hist = series_for(df, "ACC_OWNERSHIP")
    mm_hist = series_for(df, "ACC_MM_ACCOUNT")
    own_actual = float(own_hist.loc[2024]) if 2024 in own_hist.index else 49.0
    mm_actual = float(mm_hist.loc[2024]) if 2024 in mm_hist.index else 9.45

    own_paths = {
        name: _scenario_path(scen_fc, "Account Ownership", name)
        for name in ("Optimistic", "Base Case", "Pessimistic")
    }
    mm_paths = {
        name: _scenario_path(scen_fc, "Mobile-Money", name)
        for name in ("Optimistic", "Base Case", "Pessimistic")
    }
    own_sel = own_paths[scenario_name]
    mm_sel = mm_paths[scenario_name]

    # Assumptions blurb for selected scenario
    sum_row = scen_sum[scen_sum["Scenario"] == scenario_name]
    if not sum_row.empty:
        r = sum_row.iloc[0]
        st.info(
            f"**{scenario_name}** — Trend: {r['Trend']} · "
            f"Event scale: {r['Event scale']} · Timing: {r['Event timing']}  \n"
            f"{r['Narrative']}"
        )

    # ----- Dynamic KPIs for selected scenario -----
    st.subheader(f"Forecast values — {scenario_name}")
    c1, c2, c3 = st.columns(3)
    for col, year in zip((c1, c2, c3), FUTURE_YEARS):
        with col:
            st.metric(
                f"{year} Ownership",
                f"{own_sel.get(year, float('nan')):.1f}%",
                delta=f"{own_sel.get(year, own_actual) - own_actual:+.1f} pp vs 2024",
            )
            st.metric(
                f"{year} Digital Usage",
                f"{mm_sel.get(year, float('nan')):.1f}%",
                delta=f"{mm_sel.get(year, mm_actual) - mm_actual:+.1f} pp vs 2024",
            )

    # Confidence interval snapshot for selected year path
    st.markdown("##### Confidence intervals (envelope at each year)")
    ci_rows = []
    for y in FUTURE_YEARS:
        ci_rows.append(
            {
                "Year": y,
                "Selected ownership": round(own_sel[y], 1),
                "CI low (Pes)": round(own_paths["Pessimistic"][y], 1),
                "CI high (Opt)": round(own_paths["Optimistic"][y], 1),
                "Selected usage": round(mm_sel[y], 1),
                "Usage CI low": round(mm_paths["Pessimistic"][y], 1),
                "Usage CI high": round(mm_paths["Optimistic"][y], 1),
            }
        )
    st.dataframe(pd.DataFrame(ci_rows), use_container_width=True, hide_index=True)

    # Growth rates
    st.markdown("##### Growth rates")
    g1, g2 = st.columns(2)
    with g1:
        st.caption("Account Ownership")
        st.dataframe(_growth_table(own_actual, own_sel), use_container_width=True, hide_index=True)
    with g2:
        st.caption("Digital Payment Usage (MM account rate)")
        st.dataframe(_growth_table(mm_actual, mm_sel), use_container_width=True, hide_index=True)

    # ----- Selected-scenario charts (update with selector) -----
    st.subheader("Selected scenario charts")
    st.plotly_chart(
        fig_selected_scenario(
            own_hist,
            own_sel,
            scenario_name,
            own_paths,
            title=f"Account Ownership — {scenario_name}",
            y_title="Adults with an account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.plotly_chart(
        fig_selected_scenario(
            mm_hist,
            mm_sel,
            scenario_name,
            mm_paths,
            title=f"Digital Payment Usage — {scenario_name}",
            y_title="Adults with a mobile-money account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )

    # ----- All-three comparison -----
    st.subheader("All scenarios compared")
    st.plotly_chart(
        fig_all_scenarios(
            own_hist,
            own_paths,
            title="Account Ownership: Optimistic / Base / Pessimistic",
            y_title="Adults with an account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )
    st.plotly_chart(
        fig_all_scenarios(
            mm_hist,
            mm_paths,
            title="Digital Payment Usage: Optimistic / Base / Pessimistic",
            y_title="Adults with a mobile-money account (%)",
        ),
        use_container_width=True,
        config=PLOTLY_CONFIG,
    )

    st.dataframe(
        scen_fc.round(1),
        use_container_width=True,
        hide_index=True,
    )

    # ----- Summary section -----
    st.subheader("Scenario summary")
    left, right = st.columns(2)
    with left:
        st.markdown("**Assumptions**")
        st.dataframe(scen_sum, use_container_width=True, hide_index=True)
        st.markdown(
            """
            - **Optimistic:** faster trend (+25%), stronger/earlier event impacts  
            - **Base:** historical linear trend + documented residual events on schedule  
            - **Pessimistic:** slow recent Access pace, weaker (0.4×) and delayed events  
            """
        )
    with right:
        st.markdown("**Expected outcomes (2027)**")
        out_rows = []
        for name in ("Optimistic", "Base Case", "Pessimistic"):
            out_rows.append(
                {
                    "Scenario": name,
                    "Ownership": f"{own_paths[name][2027]:.1f}%",
                    "Usage": f"{mm_paths[name][2027]:.1f}%",
                }
            )
        st.dataframe(pd.DataFrame(out_rows), use_container_width=True, hide_index=True)
        st.markdown(
            f"""
            Under **{scenario_name}**, ownership reaches
            **{own_sel[2027]:.1f}%** and digital usage **{mm_sel[2027]:.1f}%** by 2027
            (from 49% and 9.45% in 2024).
            """
        )

    st.markdown("**Policy implications**")
    if scenario_name == "Optimistic":
        st.success(
            "Implies strong delivery on Fayda, interoperability, and adoption campaigns. "
            "Prioritise KYC simplification, agent/network quality, and active-usage KPIs — "
            "not registration counts alone — to realise the upside."
        )
    elif scenario_name == "Base Case":
        st.success(
            "Reference planning case: expect gradual Access gains with a larger step if "
            "Fayda/IMF residual effects land in 2026. Monitor digital-ID enrolment and "
            "active mobile-money usage; treat the Access jump as contingent, not guaranteed."
        )
    else:
        st.warning(
            "Stress case: slow Access and delayed/weak event transmission. Focus on "
            "removing rollout bottlenecks (ID, agents, rural coverage) and protecting "
            "affordability so the system does not stall near current levels."
        )

    st.caption(
        "Use **Base** for central planning, **Optimistic/Pessimistic** as the decision envelope. "
        "Switch the selector above to refresh all charts and tables."
    )


def about_page() -> None:
    """About — purpose, methods, sources, and limitations."""
    st.header("About")
    st.markdown(
        """
This dashboard supports Ethiopia’s financial-inclusion planning with transparent
historical trends, event-aware forecasts for **2025–2027**, and three planning
scenarios (Optimistic / Base / Pessimistic).
"""
    )

    st.subheader("What this project covers")
    st.markdown(
        """
1. **Enrichment** — curated observations, events, and impact links (raw files untouched)
2. **EDA** — Access, Usage, infrastructure, and event-timeline exploration
3. **Event impact** — signed association matrix + historical validation
4. **Forecasting** — linear baseline + residual event uplifts (Fayda, IMF)
5. **Scenarios** — Optimistic / Base / Pessimistic envelopes for decision support
"""
    )

    st.subheader("Primary forecast targets")
    st.markdown(
        """
| Indicator | Definition used here |
|---|---|
| Account Ownership Rate | Share of adults with an account (`ACC_OWNERSHIP`) |
| Digital Payment Usage | Mobile-money account rate (`ACC_MM_ACCOUNT`) |
"""
    )

    st.subheader("Method snapshot")
    st.markdown(
        """
- **Baseline:** linear trend on national, all-gender observations  
- **Event-augmented:** baseline + residual matrix uplifts that mature after 2024  
  (avoids double-counting Telebirr / M-Pesa already visible in history)  
- **Uncertainty:** OLS intervals where degrees of freedom allow; otherwise the
  Optimistic–Pessimistic scenario envelope  
- **Planning stance:** use **Base** as the reference path; report Optimistic /
  Pessimistic as the decision envelope
"""
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Key artefacts")
        st.markdown(
            """
- Enriched data: `data/processed/ethiopia_fi_enriched.xlsx`
- Enrichment log: `data_enrichment_log.md`
- Notebooks: `notebooks/01`–`04`
- Forecast CSVs: `reports/*.csv`
- Stakeholder report: `reports/final_report.html`
"""
        )
    with col_b:
        st.subheader("Limitations")
        st.markdown(
            """
- Sparse annual series (wide intervals)
- Association magnitudes are expert/literature priors, not causal estimates
- Operator registrations can overstate active usage
- National aggregates only (limited equity disaggregation)
- Access upside in 2026 is **contingent** on Fayda converting into newly banked adults
"""
        )

    st.subheader("How to read the Full Report")
    st.info(
        "Open `reports/final_report.html` in a browser for the complete Medium-style "
        "stakeholder write-up (executive summary through references)."
    )
    st.caption(
        "10 Academy · Week 11 Financial Inclusion Forecasting · "
        "Built with Streamlit, Plotly, pandas, and statsmodels."
    )


# ===========================================================================
# Application entry point
# ===========================================================================
def main() -> None:
    """Configure the shell, load data, and route to the selected page."""
    st.title("Ethiopia Financial Inclusion Forecast")
    st.caption(
        "Interactive dashboard for exploratory analysis, event impacts, "
        "and 2025–2027 forecasting scenarios."
    )

    page = sidebar()

    try:
        df = load_data()
    except FileNotFoundError as exc:
        st.error(str(exc))
        render_footer()
        return

    if page == "Overview":
        overview_page(df)
    elif page == "Historical Trends":
        trends_page(df)
    elif page == "Forecasts":
        forecast_page(df)
    elif page == "Scenarios":
        scenario_page(df)
    elif page == "About":
        about_page()
    else:
        st.warning(f"Unknown page: {page}")

    # Downloads available from every page (does not alter charts above)
    downloads_panel(df)
    render_footer()


if __name__ == "__main__":
    main()
