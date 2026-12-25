from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
import requests

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "canada_ottawa_macro.csv"

REQUIRED_COLUMNS = (
    "date",
    "cpi_yoy_pct",
    "boc_policy_rate_pct",
    "unemployment_canada_pct",
    "unemployment_ottawa_pct",
    "gdp_growth_qoq_ann_pct",
    "core_cpi_yoy_pct",
)

BOC_VALET_POLICY_RATE_URL = (
    "https://www.bankofcanada.ca/valet/observations/V39079/json?recent=12"
)


def load_macro_data(path: Optional[Path] = None) -> pd.DataFrame:
    """Load and validate the bundled Canadian & Ottawa macroeconomic dataset."""
    csv_path = Path(path) if path is not None else DEFAULT_DATA_PATH
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    df["date"] = pd.to_datetime(df["date"], errors="raise")
    for col in REQUIRED_COLUMNS[1:]:
        df[col] = pd.to_numeric(df[col], errors="raise")

    df = df.sort_values("date").reset_index(drop=True)
    if df[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Dataset contains unexpected missing values.")

    return df


def fetch_boc_policy_rate_live(timeout: float = 4.0) -> Tuple[Optional[float], Optional[str]]:
    """Fetch the latest Bank of Canada policy rate from the public Valet API.

    Returns ``(rate, observation_date)`` on success, or ``(None, None)`` if unreachable.
    """
    try:
        response = requests.get(BOC_VALET_POLICY_RATE_URL, timeout=timeout)
        response.raise_for_status()
        payload = response.json()
        observations = payload.get("observations", [])
        for obs in reversed(observations):
            entry = obs.get("V39079", {})
            value = entry.get("v")
            obs_date = obs.get("d")
            if value is not None and obs_date is not None:
                return float(value), str(obs_date)
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return None, None
    return None, None
