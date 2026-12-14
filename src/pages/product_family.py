import plotly.express as px
import streamlit as st

from src.domain.calculations import (
    aggregate_product_family_performance,
    daily_forecast_summary,
)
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


def render_product_family(filtered_data):
    """Render the existing Product Family Analysis page."""

    show_page_header(
        "Product Family Analysis",
        "Understand forecasted demand across product categories.",
    )

    family_summary = aggregate_product_family_performance(
        filtered_data
    )

    total_family_sales = family_summary[
        "total_predicted_sales"
    ].sum()

    top_family = family_summary.iloc[0]
    lowest_family = family_summary.sort_values(
        "total_predicted_sales"
    ).iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Families Analysed",
            format_number(len(family_summary)),
        )

    with col2:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_family_sales),
        )

    with col3:
        show_metric(
            "Average Sales per Family",
            format_number(
                family_summary["total_predicted_sales"].mean()
            ),
        )

    with col4:
        show_metric(
            "Top Product Family",
            str(top_family["family_name"]),
        )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Top 10 Product Families")

        top_families = family_summary.nlargest(
            10,
            "total_predicted_sales",
        ).sort_values(
            "total_predicted_sales",
            ascending=True,
        )

        fig = px.bar(
            top_families,
            x="total_predicted_sales",
            y="family_name",
            orientation="h",
            title="Top 10 Product Families",
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

    with col2:
        st.markdown("#### Bottom 10 Product Families")

        bottom_families = family_summary.nsmallest(
            10,
            "total_predicted_sales",
        ).sort_values(
            "total_predicted_sales",
            ascending=True,
        )

        fig = px.bar(
            bottom_families,
            x="total_predicted_sales",
            y="family_name",
            orientation="h",
            title="Bottom 10 Product Families",
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

    with st.expander(
        "Detailed product-family analysis, rankings and insights",
        expanded=False,
    ):
        st.markdown("#### Product Family Comparison")

        fig = px.bar(
            family_summary.sort_values(
                "total_predicted_sales",
                ascending=False,
            ),
            x="family_name",
            y="total_predicted_sales",
            title="Predicted Sales by Product Family",
        )

        fig.update_traces(marker_color=ORANGE)

        fig.update_xaxes(
            tickangle=-45,
            title="Product Family",
        )

        st.plotly_chart(
            style_chart(fig, 350),
            use_container_width=True,
        )

        st.markdown("#### Individual Product Family Analysis")

        selected_family_detail = st.selectbox(
            "Choose a Product Family",
            sorted(family_summary["family_name"].unique()),
        )

        individual_family = filtered_data[
            filtered_data["family_name"] == selected_family_detail
        ]

        family_total = individual_family["predicted_sales"].sum()
        family_average = individual_family["predicted_sales"].mean()
        family_stores = individual_family["store_nbr"].nunique()

        col1, col2, col3 = st.columns(3)

        with col1:
            show_metric(
                "Family Predicted Sales",
                format_number(family_total),
            )

        with col2:
            show_metric(
                "Avg. Store–Family–Day Forecast",
                f"{family_average:,.2f}",
            )

        with col3:
            show_metric(
                "Stores Selling Family",
                format_number(family_stores),
            )

        family_daily = daily_forecast_summary(individual_family)

        fig = px.line(
            family_daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title=f"Daily Forecast — {selected_family_detail}",
        )

        fig.update_traces(
            line=dict(color=ORANGE, width=3),
        )

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True,
        )

        st.markdown("#### Complete Product Family Ranking")

        display_columns = [
            "rank",
            "product_family_id",
            "family_name",
            "total_predicted_sales",
            "average_record_sales",
            "forecast_records",
            "forecast_days",
            "stores",
            "sales_share_percent",
        ]

        family_display = family_summary[display_columns].copy()
        family_display = family_display.round(2)

        st.dataframe(
            family_display,
            use_container_width=True,
            hide_index=True,
        )

        make_download(
            family_display,
            "product_family_analysis.csv",
        )

        st.markdown("#### Product Family Insights")

        st.markdown(
            f"""
            <div class="insight-card">
                <b>Highest forecast:</b>
                {top_family['family_name']}
                with {format_number(top_family['total_predicted_sales'])}
                predicted sales.
            </div>

            <div class="insight-card">
                <b>Lowest forecast:</b>
                {lowest_family['family_name']}
                with {format_number(lowest_family['total_predicted_sales'])}
                predicted sales.
            </div>

            <div class="insight-card">
                <b>Average family forecast:</b>
                {format_number(family_summary['total_predicted_sales'].mean())}
                predicted sales per product family.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            "Product family rankings are based on model-generated "
            "forecasts, not actual observed sales.",
        )
