import plotly.express as px
import streamlit as st

from src.domain.calculations import daily_forecast_summary
from src.ui.charts import style_chart
from src.ui.components import (
    make_download,
    show_metric,
    show_page_header,
)
from src.ui.theme import ORANGE


def format_number(value):
    return f"{value:,.0f}"


def format_millions(value):
    return f"{value:,.0f}"


def render_sales_forecast(filtered_data):
    """Render the existing Sales Forecast Analysis page."""

    show_page_header(
        "Sales Forecast Analysis",
        "Explore forecast trends across the selected period.",
    )

    daily = daily_forecast_summary(filtered_data)

    total_sales = filtered_data["predicted_sales"].sum()
    average_daily_sales = daily["predicted_sales"].mean()

    highest_day = daily.loc[
        daily["predicted_sales"].idxmax()
    ]
    lowest_day = daily.loc[
        daily["predicted_sales"].idxmin()
    ]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_sales),
        )

    with col2:
        show_metric(
            "Average Daily Forecast",
            format_number(average_daily_sales),
        )

    with col3:
        show_metric(
            "Highest Forecast Day",
            highest_day["sales_date"].strftime("%d %b %Y"),
        )

    with col4:
        show_metric(
            "Forecast Days",
            format_number(len(daily)),
        )

    top_left, top_right = st.columns([1.25, 1], gap="small")

    with top_left:
        st.markdown("#### 1. Daily Forecast Trend")
        fig = px.line(
        daily,
        x="sales_date",
        y="predicted_sales",
        markers=True,
        title="Daily Predicted Sales",
        )
        fig.update_traces(
            line=dict(color=ORANGE, width=2.5),
            marker=dict(size=6),
        )
        st.plotly_chart(
            style_chart(fig, 220),
            use_container_width=True,
        )

    with top_right:
        st.markdown("#### 2. Daily Forecast Comparison")
        comparison = daily.copy()
        comparison["sales_date"] = (
            comparison["sales_date"].dt.strftime("%Y-%m-%d")
        )
        fig = px.bar(
            comparison,
            x="sales_date",
            y="predicted_sales",
            title="Daily Forecast Comparison",
        )
        fig.update_traces(marker_color=ORANGE)
        st.plotly_chart(
            style_chart(fig, 220),
            use_container_width=True,
        )

    bottom_left, bottom_right = st.columns([1, 1], gap="small")

    with bottom_left:
        st.markdown("#### 3. Forecast Distribution")
        fig = px.histogram(
            filtered_data,
            x="predicted_sales",
            nbins=50,
            title="Distribution of Predicted Sales",
        )
        fig.update_traces(marker_color=ORANGE)
        st.plotly_chart(
            style_chart(fig, 220),
            use_container_width=True,
        )

    with bottom_right:
        st.markdown("#### 4. Highest and Lowest Forecast Days")
        highest_days = daily.nlargest(5, "predicted_sales").copy()
        lowest_days = daily.nsmallest(5, "predicted_sales").copy()
        highest_days["sales_date"] = highest_days["sales_date"].dt.strftime("%Y-%m-%d")
        lowest_days["sales_date"] = lowest_days["sales_date"].dt.strftime("%Y-%m-%d")
        highest_days["predicted_sales"] = highest_days["predicted_sales"].round(2)
        lowest_days["predicted_sales"] = lowest_days["predicted_sales"].round(2)

        table_left, table_right = st.columns(2, gap="small")
        with table_left:
            st.markdown("##### Highest")
            st.dataframe(highest_days, use_container_width=True, hide_index=True)
        with table_right:
            st.markdown("##### Lowest")
            st.dataframe(lowest_days, use_container_width=True, hide_index=True)

    with st.expander(
        "Daily forecast details and CSV export",
        expanded=False,
    ):
        daily_display = daily.copy()
        daily_display["sales_date"] = (
            daily_display["sales_date"].dt.strftime("%Y-%m-%d")
        )
        daily_display["predicted_sales"] = (
            daily_display["predicted_sales"].round(2)
        )
        st.dataframe(
            daily_display,
            use_container_width=True,
            hide_index=True,
        )
        make_download(
            daily_display,
            "daily_forecast_analysis.csv",
        )

    st.caption(
        "These values are model-generated forecasts, not observed "
        "actual sales.",
    )
