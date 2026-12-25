from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.analytics import (
    compute_derived_metrics,
    fit_phillips_curve,
    generate_bilingual_insights,
    get_latest_kpis,
)
from src.data_loader import fetch_boc_policy_rate_live, load_macro_data
from src.i18n import t

st.set_page_config(
    page_title="Canada & Ottawa Macro Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def _load_enriched_data():
    return compute_derived_metrics(load_macro_data())


def main() -> None:
    with st.sidebar:
        st.header("🌐 Language / Langue")
        lang_choice = st.radio(
            label="Language / Langue",
            options=["en", "fr"],
            format_func=lambda code: "English" if code == "en" else "Français",
            label_visibility="collapsed",
        )
        st.divider()
        st.subheader(t("sidebar_settings", lang_choice))
        show_target = st.checkbox(t("show_target_label", lang_choice), value=True)
        phillips_region = st.radio(
            t("phillips_region", lang_choice),
            options=["canada", "ottawa"],
            format_func=lambda r: t("region_canada", lang_choice) if r == "canada" else t("region_ottawa", lang_choice),
        )
        source_mode = st.selectbox(
            t("data_source_label", lang_choice),
            options=["local", "live"],
            format_func=lambda m: t("source_local", lang_choice) if m == "local" else t("source_live", lang_choice),
        )

    df = _load_enriched_data()

    if source_mode == "live":
        live_rate, live_date = fetch_boc_policy_rate_live(timeout=3.0)
        if live_rate is not None and live_date is not None:
            st.sidebar.success(f"{t('live_success', lang_choice)} ({live_rate:.2f}% — {live_date})")
        else:
            st.sidebar.warning(t("live_fallback", lang_choice))

    min_year = int(df["date"].dt.year.min())
    max_year = int(df["date"].dt.year.max())
    year_range = st.sidebar.slider(
        t("date_range_label", lang_choice),
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
    )

    filtered = df[
        (df["date"].dt.year >= year_range[0]) & (df["date"].dt.year <= year_range[1])
    ].reset_index(drop=True)

    st.title(f"📊 {t('app_title', lang_choice)}")
    st.caption(t("app_subtitle", lang_choice))

    kpis = get_latest_kpis(filtered)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(
        t("kpi_cpi", lang_choice),
        f"{kpis['cpi']['value']:.2f}%",
        f"{kpis['cpi']['delta_12m']:+.2f} pp {t('kpi_delta_12m', lang_choice)}",
    )
    col2.metric(
        t("kpi_policy_rate", lang_choice),
        f"{kpis['policy_rate']['value']:.2f}%",
        f"{kpis['policy_rate']['delta_12m']:+.2f} pp {t('kpi_delta_12m', lang_choice)}",
    )
    col3.metric(
        t("kpi_real_rate", lang_choice),
        f"{kpis['real_rate']['value']:+.2f}%",
        f"{kpis['real_rate']['delta_12m']:+.2f} pp {t('kpi_delta_12m', lang_choice)}",
    )
    col4.metric(
        t("kpi_unemp_ottawa", lang_choice),
        f"{kpis['unemp_ottawa']['value']:.2f}%",
        f"{kpis['unemp_ottawa']['delta_12m']:+.2f} pp {t('kpi_delta_12m', lang_choice)}",
    )

    st.divider()

    row1_left, row1_right = st.columns(2)
    with row1_left:
        fig_inf = go.Figure()
        fig_inf.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["cpi_yoy_pct"],
                mode="lines",
                name=t("series_cpi", lang_choice),
                line=dict(width=2.5, color="#d62728"),
            )
        )
        fig_inf.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["core_cpi_yoy_pct"],
                mode="lines",
                name=t("series_core_cpi", lang_choice),
                line=dict(width=1.8, dash="dot", color="#ff7f0e"),
            )
        )
        fig_inf.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["boc_policy_rate_pct"],
                mode="lines",
                name=t("series_policy_rate", lang_choice),
                line=dict(width=2.5, color="#1f77b4"),
            )
        )
        if show_target:
            fig_inf.add_hline(
                y=2.0,
                line_dash="dash",
                line_color="#2ca02c",
                annotation_text=t("series_target", lang_choice),
            )
        fig_inf.update_layout(
            title=t("chart_inflation_rate", lang_choice),
            xaxis_title=t("axis_date", lang_choice),
            yaxis_title=t("axis_percent", lang_choice),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3),
        )
        st.plotly_chart(fig_inf, use_container_width=True)

    with row1_right:
        fig_taylor = go.Figure()
        fig_taylor.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["real_interest_rate_pct"],
                mode="lines",
                name=t("series_real_rate", lang_choice),
                line=dict(width=2.5, color="#9467bd"),
            )
        )
        fig_taylor.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["taylor_rule_rate_pct"],
                mode="lines",
                name=t("series_taylor_rule", lang_choice),
                line=dict(width=2.2, dash="dash", color="#17becf"),
            )
        )
        fig_taylor.add_hline(y=0.0, line_dash="dot", line_color="gray")
        fig_taylor.update_layout(
            title=t("chart_real_taylor", lang_choice),
            xaxis_title=t("axis_date", lang_choice),
            yaxis_title=t("axis_percent", lang_choice),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3),
        )
        st.plotly_chart(fig_taylor, use_container_width=True)

    row2_left, row2_right = st.columns(2)
    with row2_left:
        unemp_col = (
            "unemployment_canada_pct" if phillips_region == "canada" else "unemployment_ottawa_pct"
        )
        ph = fit_phillips_curve(filtered, region=phillips_region)
        fig_ph = go.Figure()
        fig_ph.add_trace(
            go.Scatter(
                x=filtered[unemp_col],
                y=filtered["cpi_yoy_pct"],
                mode="markers",
                name=t("region_canada", lang_choice) if phillips_region == "canada" else t("region_ottawa", lang_choice),
                marker=dict(size=7, opacity=0.7, color="#1f77b4"),
                text=filtered["date"].dt.strftime("%Y-%m"),
            )
        )
        fig_ph.add_trace(
            go.Scatter(
                x=ph.x_line,
                y=ph.y_line,
                mode="lines",
                name=t("series_ols_fit", lang_choice),
                line=dict(color="#d62728", width=2.5),
            )
        )
        fig_ph.update_layout(
            title=t("chart_phillips", lang_choice),
            xaxis_title=t("axis_unemployment", lang_choice),
            yaxis_title=t("axis_inflation", lang_choice),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3),
        )
        st.plotly_chart(fig_ph, use_container_width=True)
        st.caption(t("stats_caption", lang_choice).format(slope=ph.slope, r2=ph.r_squared))

    with row2_right:
        fig_u = go.Figure()
        fig_u.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["unemployment_ottawa_pct"],
                mode="lines",
                name=t("series_ottawa_unemp", lang_choice),
                line=dict(width=2.5, color="#2ca02c"),
            )
        )
        fig_u.add_trace(
            go.Scatter(
                x=filtered["date"],
                y=filtered["unemployment_canada_pct"],
                mode="lines",
                name=t("series_canada_unemp", lang_choice),
                line=dict(width=2.2, dash="dash", color="#7f7f7f"),
            )
        )
        fig_u.update_layout(
            title=t("chart_unemployment", lang_choice),
            xaxis_title=t("axis_date", lang_choice),
            yaxis_title=t("axis_unemployment", lang_choice),
            height=380,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3),
        )
        st.plotly_chart(fig_u, use_container_width=True)

    st.subheader(f"💡 {t('insights_header', lang_choice)}")
    for item in generate_bilingual_insights(filtered, lang=lang_choice):
        st.markdown(f"- {item}")

    with st.expander(t("data_table_header", lang_choice)):
        display_df = filtered.copy()
        display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(display_df, use_container_width=True)
        csv_bytes = display_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=t("download_csv", lang_choice),
            data=csv_bytes,
            file_name="canada_ottawa_macro_filtered.csv",
            mime="text/csv",
        )

    st.caption(t("footer_note", lang_choice))


if __name__ == "__main__":
    main()
