from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.analytics import (
    compute_derived_metrics,
    fit_phillips_curve,
    generate_bilingual_insights,
    get_latest_kpis,
)
from src.cli import build_summary
from src.data_loader import REQUIRED_COLUMNS, load_macro_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_dataset_integrity() -> None:
    df = load_macro_data()
    assert len(df) == 120
    assert all(col in df.columns for col in REQUIRED_COLUMNS)
    assert not df[list(REQUIRED_COLUMNS)].isna().any().any()
    assert df["date"].is_monotonic_increasing


def test_derived_metrics_formulas() -> None:
    sample = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-02-01"]),
            "cpi_yoy_pct": [3.0, 2.0],
            "boc_policy_rate_pct": [5.0, 4.0],
            "unemployment_canada_pct": [6.0, 6.2],
            "unemployment_ottawa_pct": [5.0, 5.1],
            "gdp_growth_qoq_ann_pct": [2.0, 1.0],
            "core_cpi_yoy_pct": [2.8, 2.1],
        }
    )
    out = compute_derived_metrics(sample)
    # Real rate = policy - cpi
    assert out.loc[0, "real_interest_rate_pct"] == pytest.approx(2.0)
    assert out.loc[1, "real_interest_rate_pct"] == pytest.approx(2.0)
    # Taylor rule = 2.0 + pi + 0.5*(pi-2) + 0.5*(gdp-2)
    assert out.loc[0, "taylor_rule_rate_pct"] == pytest.approx(5.5)
    assert out.loc[1, "taylor_rule_rate_pct"] == pytest.approx(3.5)
    assert out.loc[0, "ottawa_vs_canada_gap_pp"] == pytest.approx(-1.0)


def test_phillips_curve_ols_math() -> None:
    # Exact negative linear relationship: y = 10 - 1.5 * x
    x_vals = [4.0, 5.0, 6.0, 7.0, 8.0]
    y_vals = [10.0 - 1.5 * x for x in x_vals]
    df = pd.DataFrame(
        {
            "date": pd.date_range("2020-01-01", periods=5, freq="MS"),
            "cpi_yoy_pct": y_vals,
            "unemployment_canada_pct": x_vals,
            "unemployment_ottawa_pct": [x - 0.5 for x in x_vals],
        }
    )
    res = fit_phillips_curve(df, region="canada")
    assert res.slope == pytest.approx(-1.5, abs=1e-3)
    assert res.intercept == pytest.approx(10.0, abs=1e-3)
    assert res.r_squared == pytest.approx(1.0, abs=1e-3)
    assert len(res.x_line) == len(res.y_line) == 50


def test_phillips_curve_invalid_region() -> None:
    df = load_macro_data()
    with pytest.raises(ValueError):
        fit_phillips_curve(df, region="toronto")


def test_get_latest_kpis_and_deltas() -> None:
    df = compute_derived_metrics(load_macro_data())
    kpis = get_latest_kpis(df)
    for key in ("cpi", "policy_rate", "real_rate", "unemp_ottawa", "unemp_canada", "taylor_rule"):
        assert key in kpis
        assert "value" in kpis[key]
        assert "delta_12m" in kpis[key]
    expected_cpi = round(float(df.iloc[-1]["cpi_yoy_pct"]), 2)
    assert kpis["cpi"]["value"] == expected_cpi


def test_bilingual_insights() -> None:
    df = compute_derived_metrics(load_macro_data())
    en_insights = generate_bilingual_insights(df, lang="en")
    fr_insights = generate_bilingual_insights(df, lang="fr")
    assert len(en_insights) == 4
    assert len(fr_insights) == 4
    assert any("CPI inflation" in s for s in en_insights)
    assert any("inflation IPC" in s for s in fr_insights)


def test_cli_outputs_en_and_fr() -> None:
    proc_en = subprocess.run(
        [sys.executable, "-m", "src.cli", "--lang", "en", "--format", "markdown"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Macroeconomic Brief" in proc_en.stdout

    proc_fr = subprocess.run(
        [sys.executable, "-m", "src.cli", "--lang", "fr", "--format", "json"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    parsed = json.loads(proc_fr.stdout)
    assert parsed["language"] == "fr"
    assert parsed["period"]["observations"] == 120


def test_build_summary_table_format() -> None:
    text = build_summary(lang="en", fmt="table")
    assert "CPI Inflation" in text
    assert "Phillips Curve" in text


def test_streamlit_app_runs_cleanly_en_and_fr() -> None:
    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.run()
    assert not at.exception
    assert len(at.metric) == 4

    # Switch language radio to French
    lang_radio = at.sidebar.radio[0]
    lang_radio.set_value("fr")
    at.run()
    assert not at.exception
    assert any("Ottawa-Gatineau" in title.value for title in at.title)
