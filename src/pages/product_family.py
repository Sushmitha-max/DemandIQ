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
    return f"{value:,.0f}"


def render_product_family(filtered_data, family_ranking_data=None):
    """Render the existing Product Family Analysis page."""

    show_page_header(
        "Product Family Analysis",
        "Understand forecasted demand across product categories.",
    )

    family_ranking_data = (
        filtered_data
        if family_ranking_data is None
        else family_ranking_data
    )
    family_summary = aggregate_product_family_performance(
        family_ranking_data
    )

    total_family_sales = family_summary[
        "total_predicted_sales"
    ].sum()

    top_family = (
        family_summary.iloc[0]
        if not family_summary.empty
        else None
    )
    lowest_family = (
        family_summary.sort_values(
            "total_predicted_sales"
        ).iloc[0]
        if not family_summary.empty
        else None
    )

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
            (
                str(top_family["family_name"])
                if top_family is not None
                else "N/A"
            ),
        )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Top 10 Product Families")
        if len(family_summary) < 2:
            st.info(
                "Top 10 ranking requires at least two product "
                "families after filters."
            )
        else:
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
                style_chart(fig, 280, margin_left=120),
                use_container_width=True,
            )

    with col2:
        st.markdown("#### Bottom 10 Product Families")
        if len(family_summary) < 2:
            st.info(
                "Bottom 10 ranking requires at least two product "
                "families after filters."
            )
        else:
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
                style_chart(fig, 280, margin_left=120),
                use_container_width=True,
            )

    st.markdown("#### 2. Product-Family Sales Comparison")
    comparison = family_summary.sort_values(
        "total_predicted_sales",
        ascending=False,
    ).copy()
    fig = px.bar(
        comparison,
        x="total_predicted_sales",
        y="family_name",
        orientation="h",
        title="Predicted Sales by Product Family",
    )
    fig.update_traces(
        marker_color=ORANGE,
        texttemplate=None,
    )
    fig.update_layout(
        yaxis=dict(
            categoryorder="array",
            categoryarray=comparison["family_name"].tolist(),
            title="Product Family",
            title_font=dict(size=11),
            tickfont=dict(size=9),
        ),
        xaxis=dict(
            title="Predicted Sales",
            tickformat=",.0f",
            tickfont=dict(size=11),
        ),
        title_font=dict(size=14),
    )
    st.plotly_chart(
        style_chart(fig, 520, margin_left=175),
        use_container_width=True,
    )

    individual_col, insight_col = st.columns([2, 1], gap="small")

    with individual_col:
        st.markdown("#### 3. Individual Product-Family Analysis")
        individual_family_options = sorted(
            filtered_data["family_name"].unique()
        )
        selected_family_detail = st.selectbox(
            "Choose a Product Family",
            individual_family_options,
            key="product_family_visible_family",
        )
        individual_family = filtered_data[
            filtered_data["family_name"] == selected_family_detail
        ]
        family_daily = daily_forecast_summary(individual_family)
        fig = px.line(
            family_daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title=f"Daily Forecast — {selected_family_detail}",
        )
        fig.update_traces(
            line=dict(color=ORANGE, width=2.5),
            marker=dict(size=5),
        )
        st.plotly_chart(
            style_chart(fig, 240),
            use_container_width=True,
        )

    st.markdown("#### 4. Complete Product Family Ranking")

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
        height=240,
    )

    make_download(
        family_display,
        "product_family_analysis.csv",
    )
