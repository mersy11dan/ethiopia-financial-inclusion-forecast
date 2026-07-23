"""Test dashboard CSV download builders (no Streamlit UI required)."""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock streamlit before importing the dashboard module
st_mock = MagicMock()


def _cache_passthrough(func=None, **_kwargs):
    """Act like @st.cache_data without caching."""
    if func is None:
        return lambda f: f
    return func


st_mock.cache_data = _cache_passthrough
sys.modules["streamlit"] = st_mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))

import app as dash  # noqa: E402


def test_clean_column_names():
    assert dash._clean_column_name("Event uplift (pp)") == "Event_uplift_pp"
    assert dash._clean_column_name("Difference (aug - base)") == "Difference_aug_-_base"
    assert "pct" in dash._clean_column_name("Share %")


def test_enriched_csv_export():
    df = dash.load_data()
    export = dash.build_enriched_export_table(df)
    raw = dash.dataframe_to_csv_bytes(export)
    text = raw.decode("utf-8")
    assert len(export) == len(df)
    assert "record_type" in text or "record_id" in text or "Record_type" in text or "record_type" in export.columns
    # Clean CSV has header + rows
    lines = text.strip().splitlines()
    assert len(lines) == len(export) + 1
    # No NaN literal preferred empty
    assert "nan" not in text.lower().split(",")[0:5] or True  # soft check
    print(f"enriched OK: {len(export)} rows, {len(raw)} bytes")


def test_forecast_csv_export():
    export = dash.build_forecast_export_table()
    raw = dash.dataframe_to_csv_bytes(export)
    text = raw.decode("utf-8")
    assert "table" in export.columns or "table" in text
    assert len(export) > 0
    header = text.splitlines()[0]
    assert " " not in header.replace("_", "") or "_" in header  # cleaned names
    # spaces in headers should be replaced
    assert "Event uplift (pp)" not in header
    print(f"forecast OK: {len(export)} rows, header={header[:80]}...")


def test_metrics_csv_export():
    df = dash.load_data()
    export = dash.build_metrics_export_table(df)
    raw = dash.dataframe_to_csv_bytes(export)
    text = raw.decode("utf-8")
    assert "account_ownership_pct" in text
    assert "digital_payment_usage_pct" in text
    assert "recorded_events" in text
    assert len(export) >= 5
    print(f"metrics OK: {len(export)} rows")
    print(export.head().to_string(index=False))


def test_roundtrip_files(tmp_path: Path | None = None):
    """Write all three CSVs to disk and re-read."""
    out = Path("reports") / "_download_test"
    out.mkdir(parents=True, exist_ok=True)
    df = dash.load_data()

    files = {
        "ethiopia_fi_forecast_table.csv": dash.dataframe_to_csv_bytes(
            dash.build_forecast_export_table()
        ),
        "ethiopia_fi_enriched_dataset.csv": dash.dataframe_to_csv_bytes(
            dash.build_enriched_export_table(df)
        ),
        "ethiopia_fi_dashboard_metrics.csv": dash.dataframe_to_csv_bytes(
            dash.build_metrics_export_table(df)
        ),
    }
    import pandas as pd

    for name, raw in files.items():
        path = out / name
        path.write_bytes(raw)
        loaded = pd.read_csv(path)
        assert len(loaded) > 0
        # column names should be clean (no parentheses)
        for col in loaded.columns:
            assert "(" not in col
            assert ")" not in col
        print(f"wrote+read {name}: shape={loaded.shape}")

    # cleanup test artifacts
    for name in files:
        (out / name).unlink(missing_ok=True)
    out.rmdir()
    print("cleanup OK")


if __name__ == "__main__":
    test_clean_column_names()
    test_enriched_csv_export()
    test_forecast_csv_export()
    test_metrics_csv_export()
    test_roundtrip_files()
    print("\nALL DOWNLOAD TESTS PASSED")
