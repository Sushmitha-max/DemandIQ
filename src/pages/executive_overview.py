import pandas as pd
import plotly.express as px
import streamlit as st

from src.domain.calculations import (
    daily_forecast_summary,
    product_family_forecast_totals,
    store_forecast_totals,
)
from src.ui.charts import style_chart
from src.ui.components import (
    show_metric,
    show_page_header,
)
from src.ui.theme import ORANGE


def format_number(value):
    return f"{value:,.0f}"


def format_millions(value):
    return f"{value:,.0f}"


def render_executive_overview(
    filtered_data,
    minimum_date=None,
    maximum_date=None,
):
    """Render the existing Executive Overview page."""

    show_page_header(
        "Executive Overview",
        "A high-level view of forecasted sales performance.",
    )

    total_sales = filtered_data["predicted_sales"].sum()
    average_sales = filtered_data["predicted_sales"].mean()
    total_stores = filtered_data["store_nbr"].nunique()
    total_families = filtered_data["family_name"].nunique()
    total_days = filtered_data["sales_date"].nunique()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_sales),
        )

    with col2:
        show_metric(
            "Avg. Store–Family–Day Forecast",
            f"{average_sales:,.2f}",
        )

    with col3:
        show_metric(
            "Stores Analysed",
            format_number(total_stores),
        )

    with col4:
        show_metric(
            "Product Families",
            format_number(total_families),
        )

    daily = daily_forecast_summary(filtered_data)
    store_summary = store_forecast_totals(filtered_data)
    family_summary = product_family_forecast_totals(filtered_data)

    main_col, side_col = st.columns([3, 2], gap="small")

    with main_col:
        st.markdown("#### Daily Sales Forecast")
        fig = px.line(
            daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title="Total Predicted Sales by Date",
        )
        fig.update_traces(
            line=dict(color=ORANGE, width=2.5),
            marker=dict(size=6),
        )
        fig.update_yaxes(title="Predicted Sales")
        fig.update_xaxes(title="Date")
        st.plotly_chart(
            style_chart(fig, 480),
            use_container_width=True,
        )

    with side_col:
        st.markdown("#### Top 10 Stores")
        top_stores = store_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True,
        ).copy()
        top_stores["store_nbr"] = (
            top_stores["store_nbr"].astype(str)
        )

        fig = px.bar(
            top_stores,
            x="predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Top Performing Stores",
        )

        fig.update_traces(marker_color=ORANGE)
        fig.update_yaxes(dtick=1, tickfont=dict(size=11))

        st.plotly_chart(
            style_chart(fig, 250, margin_left=70),
            use_container_width=True,
        )

        st.markdown("#### Top 10 Product Families")
        top_families = family_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True,
        )

        fig = px.bar(
            top_families,
            x="predicted_sales",
            y="family_name",
            orientation="h",
            title="Top Product Families",
        )

        fig.update_traces(marker_color=ORANGE)
        fig.update_yaxes(dtick=1, tickfont=dict(size=10))

        st.plotly_chart(
            style_chart(fig, 250, margin_left=120),
            use_container_width=True,
        )

    if minimum_date is None:
        minimum_date = filtered_data["sales_date"].min().date()
    if maximum_date is None:
        maximum_date = filtered_data["sales_date"].max().date()

    with st.expander(
        "Forecast summary and dataset coverage",
        expanded=False,
    ):
        summary = pd.DataFrame({
            "Metric": [
                "Forecast Period",
                "Forecast Days",
                "Total Stores",
                "Product Families",
                "Total Forecast Records",
                "Total Predicted Sales",
            ],
            "Value": [
                f"{minimum_date} to {maximum_date}",
                total_days,
                total_stores,
                total_families,
                len(filtered_data),
                format_number(total_sales),
            ],
        })
        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True,
        )
