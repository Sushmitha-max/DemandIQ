import plotly.express as px
import streamlit as st

from src.domain.calculations import (
    daily_forecast_summary,
    product_family_forecast_totals,
    store_forecast_totals,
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


def render_business_insights(filtered_data):
    """Render the existing Business Insights page."""

    show_page_header(
        "Business Insights",
        "Translate forecast patterns into practical business observations.",
    )

    total_sales = filtered_data["predicted_sales"].sum()
    daily = daily_forecast_summary(filtered_data)
    store_summary = store_forecast_totals(filtered_data)
    family_summary = product_family_forecast_totals(filtered_data)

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
            <b>1. Store performance:</b>
            Store {int(best_store['store_nbr'])} has the highest
            predicted sales at
            {format_number(best_store['predicted_sales'])}.
        </div>

        <div class="insight-card">
            <b>2. Lowest store forecast:</b>
            Store {int(lowest_store['store_nbr'])} has the lowest
            predicted sales at
            {format_number(lowest_store['predicted_sales'])}.
        </div>

        <div class="insight-card">
            <b>3. Product family performance:</b>
            {best_family['family_name']} has the highest
            predicted sales at
            {format_number(best_family['predicted_sales'])}.
        </div>

        <div class="insight-card">
            <b>4. Lowest product family forecast:</b>
            {lowest_family['family_name']} has the lowest
            predicted sales at
            {format_number(lowest_family['predicted_sales'])}.
        </div>

        <div class="insight-card">
            <b>5. Daily forecast variation:</b>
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

    st.markdown(
        """
        <div class="insight-card">
            <b>1. Inventory planning:</b>
            Use the daily and product-family forecasts as one input
            when planning inventory and replenishment.
        </div>

        <div class="insight-card">
            <b>2. Store-level planning:</b>
            Review high-forecast stores to understand their
            expected demand and prepare suitable stock levels.
        </div>

        <div class="insight-card">
            <b>3. Investigate lower forecasts:</b>
            Examine lower-forecast stores and product families
            before making operational decisions. A lower forecast
            does not automatically mean poor performance.
        </div>

        <div class="insight-card">
            <b>4. Monitor forecast performance:</b>
            Compare future actual sales against predictions
            when actual data becomes available. Track errors
            over time and retrain the model when appropriate.
        </div>

        <div class="insight-card">
            <b>5. Improve decision-making:</b>
            Combine forecasts with promotions, stock availability,
            seasonal patterns and business knowledge.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Store Forecast Comparison")

    fig = px.bar(
        store_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True,
        ).assign(
            store_nbr=lambda frame:
                frame["store_nbr"].astype(str)
        ),
        x="predicted_sales",
        y="store_nbr",
        orientation="h",
        title="Top 10 Stores by Predicted Sales",
    )

    fig.update_traces(marker_color=ORANGE)

    st.plotly_chart(
        style_chart(fig, 280, margin_left=70),
        use_container_width=True,
    )

    st.markdown("#### Product Family Forecast Comparison")

    fig = px.bar(
        family_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True,
        ),
        x="predicted_sales",
        y="family_name",
        orientation="h",
        title="Top 10 Product Families by Predicted Sales",
    )

    fig.update_traces(marker_color=ORANGE)

    st.plotly_chart(
        style_chart(fig, 280, margin_left=120),
        use_container_width=True,
    )

    st.warning(
        "Important: These insights are derived from model-generated "
        "forecasts for the test period. They are not confirmed actual "
        "sales results or causal business findings. Validate them "
        "against actual sales before making operational decisions.",
    )
