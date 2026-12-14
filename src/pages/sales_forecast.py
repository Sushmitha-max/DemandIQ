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
    return f"{value / 1_000_000:.2f}M"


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

    st.markdown(
        '<div class="section-title">Forecast Trend</div>',
        unsafe_allow_html=True,
    )

    fig = px.line(
        daily,
        x="sales_date",
        y="predicted_sales",
        markers=True,
        title="Daily Predicted Sales",
    )

    fig.update_traces(
        line=dict(color=ORANGE, width=3),
        marker=dict(size=7),
    )

    st.plotly_chart(
        style_chart(fig, 340),
        use_container_width=True,
    )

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

    with st.expander(
        "Forecast distribution",
        expanded=False,
    ):
        fig = px.histogram(
            filtered_data,
            x="predicted_sales",
            nbins=50,
            title="Distribution of Predicted Sales",
        )
        fig.update_traces(marker_color=ORANGE)
        st.plotly_chart(
            style_chart(fig, 300),
            use_container_width=True,
        )

    st.caption(
        "These values are model-generated forecasts, not observed "
        "actual sales.",
    )
