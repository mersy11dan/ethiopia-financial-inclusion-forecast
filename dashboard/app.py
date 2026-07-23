"""
Ethiopia Financial Inclusion Forecasting — Streamlit Dashboard

Application shell only: page config, cached data loading, sidebar navigation,
and placeholder pages. Visualizations and page logic are intentionally deferred.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
ENRICHED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "ethiopia_fi_enriched.xlsx"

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


# ===========================================================================
# Page placeholders
# ===========================================================================
def overview_page(df: pd.DataFrame) -> None:
    """Overview — dataset snapshot and project context (placeholder)."""
    _placeholder(
        "Overview",
        "High-level view of the enriched financial-inclusion dataset, "
        "record types, and key indicators. "
        f"Currently loaded: **{len(df):,}** records × **{df.shape[1]}** columns.",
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
    """Configure the shell, load data, route to the selected placeholder page."""
    st.title("Ethiopia Financial Inclusion Forecast")
    st.caption(
        "Interactive dashboard for exploratory analysis, event impacts, "
        "and 2025–2027 forecasting scenarios."
    )

    # Sidebar navigation
    page = sidebar()

    # Cached load of the processed enriched dataset
    try:
        df = load_data()
    except FileNotFoundError as exc:
        st.error(str(exc))
        render_footer()
        return

    # Route to placeholder pages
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
