import plotly.graph_objects as go
import streamlit as st

from src.domain.calculations import (
    calculate_daily_forecast_changes,
    daily_forecast_summary,
    product_family_contribution_summary,
    store_contribution_summary,
)
from src.ui.charts import style_chart
from src.ui.components import (
    show_empty_message,
    show_metric,
    show_page_header,
)
from src.ui.theme import ORANGE


def format_number(value):
    return f"{value:,.0f}"


def format_millions(value):
    return f"{value:,.0f}"


def build_store_ranking_chart(store_summary):
    """Build a horizontal bar chart with one bar per ranked store."""

    ranked = (
        store_summary.head(10)
        .sort_values("total_predicted_sales", ascending=False)
        .copy()
    )
    labels = ranked["store_nbr"].astype(str).tolist()
    values = ranked["total_predicted_sales"].astype(float).tolist()

    fig = go.Figure(
        data=[
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker_color=ORANGE,
                hovertemplate=(
                    "Store %{y}<br>"
                    "Predicted sales: %{x:,.0f}"
                    "<extra></extra>"
                ),
            )
        ]
    )
    fig.update_layout(
        title="Top 10 Stores by Predicted Sales",
        yaxis={
            "categoryorder": "array",
            "categoryarray": labels,
            "autorange": "reversed",
        },
        xaxis={"title": "Predicted Sales"},
    )
    return style_chart(fig, 280, margin_left=70)


def build_family_ranking_chart(family_summary):
    """Build a horizontal bar chart with one bar per ranked family."""

    ranked = (
        family_summary.head(10)
        .sort_values("total_predicted_sales", ascending=False)
        .copy()
    )
    labels = ranked["family_name"].astype(str).tolist()
    values = ranked["total_predicted_sales"].astype(float).tolist()

    fig = go.Figure(
        data=[
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker_color=ORANGE,
                hovertemplate=(
                    "Product family: %{y}<br>"
                    "Predicted sales: %{x:,.0f}"
                    "<extra></extra>"
                ),
            )
        ]
    )
    fig.update_layout(
        title="Top 10 Product Families by Predicted Sales",
        yaxis={
            "categoryorder": "array",
            "categoryarray": labels,
            "autorange": "reversed",
        },
        xaxis={"title": "Predicted Sales"},
    )
    return style_chart(fig, 280, margin_left=120)


def build_store_recommendation(store_summary):
    """Build one deterministic store review recommendation."""

    if store_summary.empty:
        return None

    best_store = store_summary.iloc[0]
    share = float(best_store["sales_share_percent"])
    if share >= 20:
        return (
            f"Review Store {int(best_store['store_nbr'])}: "
            f"it contributes {format_number(best_store['total_predicted_sales'])} "
            f"forecast sales, or {share:.1f}% of the filtered total. "
            "Include this store in closer demand-planning review."
        )
    return None


def build_family_recommendation(family_summary):
    """Build one deterministic product-family concentration recommendation."""

    if family_summary.empty:
        return None

    top_families = family_summary.head(3)
    concentration = float(top_families["sales_share_percent"].sum())
    names = ", ".join(str(name) for name in top_families["family_name"])
    forecast = top_families["total_predicted_sales"].sum()
    leading_share = float(top_families.iloc[0]["sales_share_percent"])

    if concentration >= 50:
        lead_description = (
            "leading three families"
            if len(top_families) >= 3
            else "leading families"
        )
        return (
            f"Review concentration across {names}: "
            f"{top_families.iloc[0]['family_name']} contributes "
            f"{leading_share:.1f}% individually; "
            f"the {lead_description} contribute "
            f"{format_number(forecast)} forecast sales, or "
            f"{concentration:.1f}% of the filtered total. "
            "Use this evidence to prioritize category-level planning review."
        )
    return None


def build_daily_recommendation(daily_changes):
    """Build deterministic evidence for unusual daily movements."""

    if daily_changes.empty:
        return None

    anomalies = daily_changes[daily_changes["is_anomaly"]]
    if not anomalies.empty:
        anomaly = anomalies.iloc[
            anomalies["absolute_change"].abs().argmax()
        ]
        percentage = anomaly["percentage_change"]
        threshold = anomaly["anomaly_threshold_percent"]
        direction = "increase" if anomaly["absolute_change"] >= 0 else "decrease"
        return (
            f"Review the forecast {direction} on "
            f"{anomaly['sales_date'].strftime('%d %b %Y')}: "
            f"{format_number(anomaly['absolute_change'])} units "
            f"({percentage:+.1f}%) from the previous day, "
            f"above the transparent robust threshold of "
            f"{threshold:.1f}%."
        )

    daily = daily_changes.dropna(
        subset=["predicted_sales"]
    )
    if daily.empty:
        return None

    best_day = daily.loc[daily["predicted_sales"].idxmax()]
    low_day = daily.loc[daily["predicted_sales"].idxmin()]
    if len(daily) == 1:
        return (
            f"Review the available forecast day "
            f"{best_day['sales_date'].strftime('%d %b %Y')}: "
            f"{format_number(best_day['predicted_sales'])} predicted sales "
            "has no prior day in the filtered period for movement comparison."
        )

    return (
        f"Review the forecast range: "
        f"{format_number(best_day['predicted_sales'])} on "
        f"{best_day['sales_date'].strftime('%d %b %Y')} is highest, "
        f"while {format_number(low_day['predicted_sales'])} on "
        f"{low_day['sales_date'].strftime('%d %b %Y')} is lowest."
    )


def render_business_insights(
    filtered_data,
    store_ranking_data=None,
    family_ranking_data=None,
):
    """Render the existing Business Insights page."""

    show_page_header(
        "Business Insights",
        "Translate forecast patterns into practical business observations.",
    )

    total_sales = filtered_data["predicted_sales"].sum()
    daily = daily_forecast_summary(filtered_data)
    daily_changes = calculate_daily_forecast_changes(daily)
    store_summary = store_contribution_summary(filtered_data)
    family_summary = product_family_contribution_summary(filtered_data)
    store_chart_summary = store_contribution_summary(
        filtered_data
        if store_ranking_data is None
        else store_ranking_data
    )
    family_chart_summary = product_family_contribution_summary(
        filtered_data
        if family_ranking_data is None
        else family_ranking_data
    )

    if (
        daily.empty
        or store_summary.empty
        or family_summary.empty
    ):
        show_empty_message()
        return

    best_store = store_summary.iloc[0]
    lowest_store = store_summary.iloc[-1]

    best_family = family_summary.iloc[0]
    lowest_family = family_summary.iloc[-1]

    best_day = daily.loc[
        daily["predicted_sales"].idxmax()
    ]
    low_day = daily.loc[
        daily["predicted_sales"].idxmin()
    ]

    col1, col2, col3 = st.columns(3)

    with col1:
        show_metric(
            "Total Forecast",
            format_millions(total_sales),
        )

    with col2:
        show_metric(
            "Highest Forecast Day",
            best_day["sales_date"].strftime("%d %b %Y"),
        )

    with col3:
        show_metric(
            "Stores Analysed",
            format_number(len(store_summary)),
        )

    st.markdown("#### Key Findings")

    st.markdown(
        f"""
        <div class="insight-card">
            <b>1. Highest store contribution:</b>
            Store {int(best_store['store_nbr'])} contributes
            {format_number(best_store['total_predicted_sales'])}
            forecast sales, or
            {best_store['sales_share_percent']:.1f}% of the filtered total.
        </div>

        <div class="insight-card">
            <b>2. Lowest store contribution:</b>
            Store {int(lowest_store['store_nbr'])} contributes
            {format_number(lowest_store['total_predicted_sales'])}
            forecast sales, or
            {lowest_store['sales_share_percent']:.1f}% of the filtered total.
        </div>

        <div class="insight-card">
            <b>3. Leading product-family concentration:</b>
            {best_family['family_name']} contributes
            {format_number(best_family['total_predicted_sales'])}
            forecast sales, or
            {best_family['sales_share_percent']:.1f}% of the filtered total.
        </div>

        <div class="insight-card">
            <b>4. Lowest product-family contribution:</b>
            {lowest_family['family_name']} contributes
            {format_number(lowest_family['total_predicted_sales'])}
            forecast sales, or
            {lowest_family['sales_share_percent']:.1f}% of the filtered total.
            This is forecast concentration, not evidence of low profitability.
        </div>

        <div class="insight-card">
            <b>5. Daily forecast extremes:</b>
            The highest daily forecast is
            {format_number(best_day['predicted_sales'])}
            on {best_day['sales_date'].strftime('%d %b %Y')}.
            The lowest is
            {format_number(low_day['predicted_sales'])}
            on {low_day['sales_date'].strftime('%d %b %Y')}.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Business Recommendations")

    recommendation_count = 0

    store_recommendation = build_store_recommendation(store_summary)
    if store_recommendation:
        recommendation_count += 1
        st.markdown(
            f'<div class="insight-card"><b>{recommendation_count}. '
            f'Store contribution:</b> {store_recommendation}</div>',
            unsafe_allow_html=True,
        )

    family_recommendation = build_family_recommendation(family_summary)
    if family_recommendation:
        recommendation_count += 1
        st.markdown(
            f'<div class="insight-card"><b>{recommendation_count}. '
            f'Product-family concentration:</b> '
            f'{family_recommendation}</div>',
            unsafe_allow_html=True,
        )

    daily_recommendation = build_daily_recommendation(daily_changes)
    if daily_recommendation:
        recommendation_count += 1
        st.markdown(
            f'<div class="insight-card"><b>{recommendation_count}. '
            f'Daily movement:</b> {daily_recommendation}</div>',
            unsafe_allow_html=True,
        )

    if recommendation_count == 0:
        st.info(
            "No deterministic concentration or movement recommendations "
            "met the displayed evidence thresholds."
        )

    st.markdown("#### Store Forecast Comparison")
    st.plotly_chart(
        build_store_ranking_chart(store_chart_summary),
        use_container_width=True,
    )

    st.markdown("#### Product Family Forecast Comparison")
    st.plotly_chart(
        build_family_ranking_chart(family_chart_summary),
        use_container_width=True,
    )

    st.info(
        "Methodology: This page summarizes model-generated forecast "
        "estimates for the active filter scope, not observed future sales "
        "or causal findings. A verified chronological validation holdout "
        "reported Random Forest WAPE of 14.15%; this is a historical "
        "validation result, not forecast-period accuracy or model confidence."
    )
