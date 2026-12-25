from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class PhillipsCurveResult:
    region: str
    slope: float
    intercept: float
    r_squared: float
    x_line: List[float]
    y_line: List[float]


def compute_derived_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Add real interest rate, Taylor Rule implied rate, and rolling averages."""
    out = df.copy()
    out["real_interest_rate_pct"] = (
        out["boc_policy_rate_pct"] - out["cpi_yoy_pct"]
    ).round(2)

    # Standard simplified Taylor Rule: r* = 2.0%, pi* = 2.0%, weights = 0.5
    out["taylor_rule_rate_pct"] = (
        2.0
        + out["cpi_yoy_pct"]
        + 0.5 * (out["cpi_yoy_pct"] - 2.0)
        + 0.5 * (out["gdp_growth_qoq_ann_pct"] - 2.0)
    ).round(2)

    out["ottawa_vs_canada_gap_pp"] = (
        out["unemployment_ottawa_pct"] - out["unemployment_canada_pct"]
    ).round(2)

    out["cpi_rolling_12m"] = out["cpi_yoy_pct"].rolling(window=12, min_periods=1).mean().round(2)
    out["policy_rate_rolling_12m"] = (
        out["boc_policy_rate_pct"].rolling(window=12, min_periods=1).mean().round(2)
    )
    return out


def fit_phillips_curve(df: pd.DataFrame, region: str = "canada") -> PhillipsCurveResult:
    """Fit a simple OLS regression of CPI inflation on unemployment rate."""
    if region not in ("canada", "ottawa"):
        raise ValueError("region must be 'canada' or 'ottawa'")

    unemp_col = (
        "unemployment_canada_pct" if region == "canada" else "unemployment_ottawa_pct"
    )
    x = df[unemp_col].to_numpy(dtype=float)
    y = df["cpi_yoy_pct"].to_numpy(dtype=float)

    if len(x) < 2 or np.isclose(np.var(x), 0.0):
        mean_y = float(np.mean(y)) if len(y) > 0 else 0.0
        return PhillipsCurveResult(
            region=region,
            slope=0.0,
            intercept=mean_y,
            r_squared=0.0,
            x_line=[float(np.min(x)), float(np.max(x))] if len(x) > 0 else [0.0, 1.0],
            y_line=[mean_y, mean_y],
        )

    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept
    ss_res = float(np.sum((y - y_pred) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

    x_min = float(np.min(x))
    x_max = float(np.max(x))
    x_line = np.linspace(x_min, x_max, 50)
    y_line = slope * x_line + intercept

    return PhillipsCurveResult(
        region=region,
        slope=round(float(slope), 4),
        intercept=round(float(intercept), 4),
        r_squared=round(float(max(0.0, min(1.0, r_squared))), 4),
        x_line=[round(float(v), 3) for v in x_line],
        y_line=[round(float(v), 3) for v in y_line],
    )


def get_latest_kpis(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """Compute latest values and 12-month deltas (in percentage points)."""
    if df.empty:
        raise ValueError("Cannot compute KPIs on an empty DataFrame.")

    enriched = compute_derived_metrics(df) if "real_interest_rate_pct" not in df.columns else df
    latest = enriched.iloc[-1]
    prev_idx = max(0, len(enriched) - 13)
    prev = enriched.iloc[prev_idx]

    metrics = (
        ("cpi_yoy_pct", "cpi"),
        ("boc_policy_rate_pct", "policy_rate"),
        ("real_interest_rate_pct", "real_rate"),
        ("unemployment_ottawa_pct", "unemp_ottawa"),
        ("unemployment_canada_pct", "unemp_canada"),
        ("taylor_rule_rate_pct", "taylor_rule"),
    )
    result: Dict[str, Dict[str, float]] = {}
    for col, key in metrics:
        value = float(latest[col])
        delta = float(latest[col] - prev[col])
        result[key] = {"value": round(value, 2), "delta_12m": round(delta, 2)}
    return result


def generate_bilingual_insights(df: pd.DataFrame, lang: str = "en") -> List[str]:
    """Generate data-driven macroeconomic takeaways in English or French."""
    if df.empty:
        return []

    enriched = compute_derived_metrics(df) if "real_interest_rate_pct" not in df.columns else df
    latest = enriched.iloc[-1]
    kpis = get_latest_kpis(enriched)
    peak_cpi_idx = enriched["cpi_yoy_pct"].idxmax()
    peak_cpi = float(enriched.loc[peak_cpi_idx, "cpi_yoy_pct"])
    peak_date = enriched.loc[peak_cpi_idx, "date"].strftime("%Y-%m")
    avg_gap = float(enriched["ottawa_vs_canada_gap_pp"].mean())
    phillips = fit_phillips_curve(enriched, region="canada")

    real_rate = kpis["real_rate"]["value"]
    taylor_gap = round(float(latest["boc_policy_rate_pct"] - latest["taylor_rule_rate_pct"]), 2)

    if lang == "fr":
        stance = "restrictive" if real_rate > 0.5 else ("accommodante" if real_rate < -0.5 else "neutre")
        ottawa_comp = "inférieur" if avg_gap < 0 else "supérieur"
        taylor_note = "au-dessus" if taylor_gap > 0 else "en dessous"
        return [
            (
                f"L'inflation IPC a culminé à {peak_cpi:.1f} % ({peak_date}) sur la période "
                f"et s'établit maintenant à {kpis['cpi']['value']:.1f} % "
                f"({kpis['cpi']['delta_12m']:+.2f} pt sur 12 mois)."
            ),
            (
                f"Avec un taux directeur de {kpis['policy_rate']['value']:.2f} % et un taux réel de "
                f"{real_rate:+.2f} %, la politique monétaire apparaît globalement {stance}."
            ),
            (
                f"Le taux directeur actuel se situe {abs(taylor_gap):.2f} pt {taylor_note} du taux "
                f"implicite de la règle de Taylor ({kpis['taylor_rule']['value']:.2f} %)."
            ),
            (
                f"Le chômage moyen à Ottawa-Gatineau est {ottawa_comp} de {abs(avg_gap):.2f} pt "
                f"à celui du Canada. Courbe de Phillips (Canada) : pente = {phillips.slope:.2f}, "
                f"R² = {phillips.r_squared:.3f}."
            ),
        ]

    stance = "restrictive" if real_rate > 0.5 else ("accommodative" if real_rate < -0.5 else "neutral")
    ottawa_comp = "below" if avg_gap < 0 else "above"
    taylor_note = "above" if taylor_gap > 0 else "below"
    return [
        (
            f"CPI inflation peaked at {peak_cpi:.1f}% ({peak_date}) during the selected period "
            f"and now stands at {kpis['cpi']['value']:.1f}% "
            f"({kpis['cpi']['delta_12m']:+.2f} pp vs. 12 months ago)."
        ),
        (
            f"With the BoC policy rate at {kpis['policy_rate']['value']:.2f}% and the real rate at "
            f"{real_rate:+.2f}%, monetary policy appears broadly {stance}."
        ),
        (
            f"The policy rate is currently {abs(taylor_gap):.2f} pp {taylor_note} the simplified "
            f"Taylor Rule implied rate ({kpis['taylor_rule']['value']:.2f}%)."
        ),
        (
            f"Ottawa-Gatineau unemployment averages {abs(avg_gap):.2f} pp {ottawa_comp} the "
            f"Canadian average. Phillips Curve (Canada): slope = {phillips.slope:.2f}, "
            f"R² = {phillips.r_squared:.3f}."
        ),
    ]
