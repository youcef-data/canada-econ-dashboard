from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

from src.analytics import (
    compute_derived_metrics,
    fit_phillips_curve,
    generate_bilingual_insights,
    get_latest_kpis,
)
from src.data_loader import load_macro_data
from src.i18n import t


def build_summary(lang: str = "en", fmt: str = "markdown", data_path: Optional[Path] = None) -> str:
    df = compute_derived_metrics(load_macro_data(data_path))
    kpis = get_latest_kpis(df)
    phillips = fit_phillips_curve(df, region="canada")
    insights = generate_bilingual_insights(df, lang=lang)
    start = df["date"].min().strftime("%Y-%m")
    end = df["date"].max().strftime("%Y-%m")

    if fmt == "json":
        payload = {
            "language": lang,
            "period": {"start": start, "end": end, "observations": len(df)},
            "kpis": kpis,
            "phillips_curve_canada": {
                "slope": phillips.slope,
                "intercept": phillips.intercept,
                "r_squared": phillips.r_squared,
            },
            "insights": insights,
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)

    if fmt == "table":
        lines = [
            f"{t('cli_title', lang)} ({start} -> {end})",
            "-" * 60,
            f"{t('kpi_cpi', lang):<30} {kpis['cpi']['value']:>6.2f}%  ({kpis['cpi']['delta_12m']:+.2f} pp)",
            f"{t('kpi_policy_rate', lang):<30} {kpis['policy_rate']['value']:>6.2f}%  ({kpis['policy_rate']['delta_12m']:+.2f} pp)",
            f"{t('kpi_real_rate', lang):<30} {kpis['real_rate']['value']:>6.2f}%  ({kpis['real_rate']['delta_12m']:+.2f} pp)",
            f"{t('kpi_unemp_ottawa', lang):<30} {kpis['unemp_ottawa']['value']:>6.2f}%  ({kpis['unemp_ottawa']['delta_12m']:+.2f} pp)",
            "-" * 60,
            f"{t('cli_phillips', lang)}: slope={phillips.slope:.4f}, R^2={phillips.r_squared:.4f}",
            "",
            t("cli_insights", lang) + ":",
        ]
        for item in insights:
            lines.append(f"  - {item}")
        return "\n".join(lines)

    # markdown
    lines = [
        f"# {t('cli_title', lang)}",
        "",
        f"**{t('cli_period', lang)}:** {start} → {end} ({len(df)} obs.)",
        "",
        f"## {t('cli_kpis', lang)}",
        "",
        "| Indicator | Value | 12m Change |",
        "|---|---:|---:|",
        f"| {t('kpi_cpi', lang)} | {kpis['cpi']['value']:.2f}% | {kpis['cpi']['delta_12m']:+.2f} pp |",
        f"| {t('kpi_policy_rate', lang)} | {kpis['policy_rate']['value']:.2f}% | {kpis['policy_rate']['delta_12m']:+.2f} pp |",
        f"| {t('kpi_real_rate', lang)} | {kpis['real_rate']['value']:.2f}% | {kpis['real_rate']['delta_12m']:+.2f} pp |",
        f"| {t('kpi_unemp_ottawa', lang)} | {kpis['unemp_ottawa']['value']:.2f}% | {kpis['unemp_ottawa']['delta_12m']:+.2f} pp |",
        "",
        f"## {t('cli_phillips', lang)}",
        f"- Slope: `{phillips.slope:.4f}` | Intercept: `{phillips.intercept:.4f}` | R²: `{phillips.r_squared:.4f}`",
        "",
        f"## {t('cli_insights', lang)}",
        "",
    ]
    for item in insights:
        lines.append(f"- {item}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a bilingual Canada & Ottawa macroeconomic brief."
    )
    parser.add_argument("--lang", choices=["en", "fr"], default="en", help="Output language.")
    parser.add_argument(
        "--format",
        dest="fmt",
        choices=["markdown", "json", "table"],
        default="markdown",
        help="Output format.",
    )
    parser.add_argument("--output", type=Path, default=None, help="Optional output file path.")
    args = parser.parse_args()

    summary = build_summary(lang=args.lang, fmt=args.fmt)
    if args.output is not None:
        args.output.write_text(summary, encoding="utf-8")
        print(f"Saved brief to {args.output}")
    else:
        print(summary)


if __name__ == "__main__":
    main()
