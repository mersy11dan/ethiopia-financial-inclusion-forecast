"""
Ethiopia Financial Inclusion Forecasting — Streamlit Dashboard

Shell + Overview page: cached data loading, sidebar navigation, KPI cards,
and Plotly charts for an executive summary. Other pages remain placeholders.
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

# Chart colour language (aligned with analysis notebooks)
COLOR_PRIMARY = "#2A6F97"
COLOR_ACCENT = "#E29578"
COLOR_GREEN = "#5C8A5A"
COLOR_GREY = "#6B7280"
PLOTLY_TEMPLATE = "plotly_white"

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


def _placeholder(title: str, description: str) -> None:
    """Shared layout for unfinished pages (no charts yet)."""
    st.header(title)
    st.info(description)
    st.markdown(
        "_This page is a structural placeholder. "
        "Charts and interactive content will be added in a later step._"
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
    """Historical Trends — Access / Usage / infrastructure time series (placeholder)."""
    n_obs = int((df["record_type"] == "observation").sum()) if "record_type" in df.columns else 0
    _placeholder(
        "Historical Trends",
        "Historical trajectories for account ownership, digital payment usage, "
        f"and related enablers ({n_obs} observation records available). "
        "Visualizations will be added here.",
    )


def forecast_page(df: pd.DataFrame) -> None:
    """Forecasts — baseline and event-augmented projections (placeholder)."""
    _placeholder(
        "Forecasts",
        "Baseline and event-augmented forecasts for Account Ownership and "
        f"Digital Payment Usage (2025–2027). Dataset ready ({len(df):,} rows). "
        "Charts and tables coming next.",
    )


def scenario_page(df: pd.DataFrame) -> None:
    """Scenarios — Optimistic / Base / Pessimistic comparison (placeholder)."""
    _placeholder(
        "Scenarios",
        "Optimistic, Base Case, and Pessimistic scenario paths with uncertainty "
        f"bands. Enriched dataset loaded ({len(df):,} rows). "
        "Interactive scenario views will be implemented later.",
    )


def about_page() -> None:
    """About — project purpose and methodology notes (placeholder)."""
    _placeholder(
        "About",
        "Project background, data sources, forecasting methodology, and "
        "limitations. Full documentation will appear on this page.",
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

    render_footer()


if __name__ == "__main__":
    main()
