from __future__ import annotations

from typing import Dict

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "page_title": "Canada & Ottawa Macro Dashboard",
        "app_title": "Canada & Ottawa-Gatineau Macroeconomic Dashboard",
        "app_subtitle": (
            "Interactive analysis of inflation, Bank of Canada policy rates, "
            "the Taylor Rule, Phillips Curve, and regional unemployment (2015–2024)."
        ),
        "sidebar_settings": "Settings",
        "language_label": "Language / Langue",
        "date_range_label": "Date range",
        "show_target_label": "Show BoC 2% inflation target",
        "data_source_label": "Data source",
        "source_local": "Bundled dataset (2015–2024)",
        "source_live": "Try live Bank of Canada API (fallback: local)",
        "live_success": "Live Bank of Canada policy rate fetched successfully.",
        "live_fallback": "Live API unavailable — using bundled dataset.",
        "kpi_cpi": "CPI Inflation (YoY)",
        "kpi_policy_rate": "BoC Policy Rate",
        "kpi_real_rate": "Real Policy Rate",
        "kpi_unemp_ottawa": "Ottawa Unemployment",
        "kpi_delta_12m": "vs 12 months ago",
        "chart_inflation_rate": "CPI Inflation vs. BoC Policy Rate",
        "chart_real_taylor": "Real Policy Rate vs. Taylor Rule Implied Rate",
        "chart_phillips": "Phillips Curve (Canada): Inflation vs. Unemployment",
        "chart_unemployment": "Unemployment Rate: Ottawa-Gatineau vs. Canada",
        "series_cpi": "CPI Inflation (%)",
        "series_core_cpi": "Core CPI (%)",
        "series_policy_rate": "BoC Policy Rate (%)",
        "series_target": "BoC 2% Target",
        "series_real_rate": "Real Policy Rate (%)",
        "series_taylor_rule": "Taylor Rule Rate (%)",
        "series_canada_unemp": "Canada (%)",
        "series_ottawa_unemp": "Ottawa-Gatineau (%)",
        "series_ols_fit": "OLS Fit",
        "axis_date": "Date",
        "axis_percent": "Percent (%)",
        "axis_unemployment": "Unemployment Rate (%)",
        "axis_inflation": "CPI Inflation YoY (%)",
        "insights_header": "Automated Macroeconomic Insights",
        "data_table_header": "Filtered Dataset",
        "download_csv": "Download filtered data (CSV)",
        "footer_note": (
            "Educational portfolio project built for economics & data analytics. "
            "Bundled monthly data is realistic illustrative data reflecting 2015–2024 Canadian macro trends."
        ),
        "phillips_region": "Phillips Curve Region",
        "region_canada": "Canada",
        "region_ottawa": "Ottawa-Gatineau",
        "stats_caption": "OLS Slope: {slope:.2f} | R²: {r2:.3f}",
        "cli_title": "Canada & Ottawa-Gatineau Macroeconomic Brief",
        "cli_period": "Period",
        "cli_kpis": "Latest Key Indicators (12-month change)",
        "cli_phillips": "Phillips Curve (OLS)",
        "cli_insights": "Key Takeaways",
    },
    "fr": {
        "page_title": "Tableau de bord macro Canada & Ottawa",
        "app_title": "Tableau de bord macroéconomique — Canada & Ottawa-Gatineau",
        "app_subtitle": (
            "Analyse interactive de l'inflation, du taux directeur de la Banque du Canada, "
            "de la règle de Taylor, de la courbe de Phillips et du chômage régional (2015–2024)."
        ),
        "sidebar_settings": "Paramètres",
        "language_label": "Langue / Language",
        "date_range_label": "Période analysée",
        "show_target_label": "Afficher la cible d'inflation de 2 % (BdC)",
        "data_source_label": "Source de données",
        "source_local": "Jeu de données local (2015–2024)",
        "source_live": "Essayer l'API en direct de la Banque du Canada (repli : local)",
        "live_success": "Taux directeur en direct de la Banque du Canada récupéré.",
        "live_fallback": "API en direct indisponible — utilisation des données locales.",
        "kpi_cpi": "Inflation IPC (a/a)",
        "kpi_policy_rate": "Taux directeur BdC",
        "kpi_real_rate": "Taux réel directeur",
        "kpi_unemp_ottawa": "Chômage Ottawa",
        "kpi_delta_12m": "vs il y a 12 mois",
        "chart_inflation_rate": "Inflation IPC vs taux directeur de la BdC",
        "chart_real_taylor": "Taux directeur réel vs taux implicite (règle de Taylor)",
        "chart_phillips": "Courbe de Phillips (Canada) : inflation vs chômage",
        "chart_unemployment": "Taux de chômage : Ottawa-Gatineau vs Canada",
        "series_cpi": "Inflation IPC (%)",
        "series_core_cpi": "IPC de base (%)",
        "series_policy_rate": "Taux directeur BdC (%)",
        "series_target": "Cible BdC 2 %",
        "series_real_rate": "Taux directeur réel (%)",
        "series_taylor_rule": "Taux règle de Taylor (%)",
        "series_canada_unemp": "Canada (%)",
        "series_ottawa_unemp": "Ottawa-Gatineau (%)",
        "series_ols_fit": "Régression MCO",
        "axis_date": "Date",
        "axis_percent": "Pourcentage (%)",
        "axis_unemployment": "Taux de chômage (%)",
        "axis_inflation": "Inflation IPC a/a (%)",
        "insights_header": "Points clés macroéconomiques automatisés",
        "data_table_header": "Données filtrées",
        "download_csv": "Télécharger les données filtrées (CSV)",
        "footer_note": (
            "Projet de portfolio éducatif en sciences économiques et analyse de données. "
            "Les données mensuelles intégrées reflètent de façon réaliste les tendances canadiennes 2015–2024."
        ),
        "phillips_region": "Région — Courbe de Phillips",
        "region_canada": "Canada",
        "region_ottawa": "Ottawa-Gatineau",
        "stats_caption": "Pente MCO : {slope:.2f} | R² : {r2:.3f}",
        "cli_title": "Synthèse macroéconomique — Canada & Ottawa-Gatineau",
        "cli_period": "Période",
        "cli_kpis": "Indicateurs clés récents (variation sur 12 mois)",
        "cli_phillips": "Courbe de Phillips (MCO)",
        "cli_insights": "Constats principaux",
    },
}


def t(key: str, lang: str = "en") -> str:
    """Return translated string for ``key`` in ``lang`` (falls back to English)."""
    language = lang if lang in TRANSLATIONS else "en"
    return TRANSLATIONS[language].get(key, TRANSLATIONS["en"].get(key, key))
