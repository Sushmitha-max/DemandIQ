import plotly.express as px
import streamlit as st

from src.domain.calculations import (
    aggregate_store_performance,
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


def render_store_performance(filtered_data):
    """Render the existing Store Performance page."""

    show_page_header(
        "Store Performance",
        "Compare forecasted sales across stores.",
    )

    store_summary = aggregate_store_performance(filtered_data)

    total_store_sales = store_summary[
        "total_predicted_sales"
    ].sum()

    top_store = store_summary.iloc[0]
    lowest_store = store_summary.sort_values(
        "total_predicted_sales"
    ).iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Stores Analysed",
            format_number(len(store_summary)),
        )

    with col2:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_store_sales),
        )

    with col3:
        show_metric(
            "Average Sales per Store",
            format_number(
                store_summary["total_predicted_sales"].mean()
            ),
        )

    with col4:
        show_metric(
            "Top Performing Store",
            f"Store {int(top_store['store_nbr'])}",
        )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Top 10 Stores")

        top_10 = store_summary.nlargest(
            10,
            "total_predicted_sales",
        ).sort_values(
            "total_predicted_sales",
            ascending=True,
        ).copy()
        top_10["store_nbr"] = top_10["store_nbr"].astype(str)

        fig = px.bar(
            top_10,
            x="total_predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Top 10 Stores",
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

    with col2:
        st.markdown("#### Bottom 10 Stores")

        bottom_10 = store_summary.nsmallest(
            10,
            "total_predicted_sales",
        ).sort_values(
            "total_predicted_sales",
            ascending=True,
        ).copy()
        bottom_10["store_nbr"] = bottom_10["store_nbr"].astype(str)

        fig = px.bar(
            bottom_10,
            x="total_predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Bottom 10 Stores",
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

    with st.expander(
        "Detailed store analysis, rankings and insights",
        expanded=False,
    ):
        st.markdown("#### All Store Comparison")

        all_store_chart = store_summary.sort_values(
            "total_predicted_sales",
            ascending=False,
        ).copy()
        all_store_chart["store_nbr"] = (
            all_store_chart["store_nbr"].astype(str)
        )

        fig = px.bar(
            all_store_chart,
            x="store_nbr",
            y="total_predicted_sales",
            title="Predicted Sales by Store",
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True,
        )

        st.markdown("#### Individual Store Analysis")

        selected_store_detail = st.selectbox(
            "Choose a Store",
            sorted(store_summary["store_nbr"].unique()),
            format_func=lambda value: f"Store {value}",
        )

        individual_store = filtered_data[
            filtered_data["store_nbr"] == selected_store_detail
        ]

        store_total = individual_store["predicted_sales"].sum()
        store_average = individual_store["predicted_sales"].mean()
        store_days = individual_store["sales_date"].nunique()

        col1, col2, col3 = st.columns(3)

        with col1:
            show_metric(
                "Store Predicted Sales",
                format_number(store_total),
            )

        with col2:
            show_metric(
                "Avg. Store–Family–Day Forecast",
                f"{store_average:,.2f}",
            )

        with col3:
            show_metric(
                "Forecast Days",
                format_number(store_days),
            )

        store_daily = daily_forecast_summary(individual_store)

        fig = px.line(
            store_daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title=f"Daily Forecast — Store {selected_store_detail}",
        )

        fig.update_traces(
            line=dict(color=ORANGE, width=3),
        )

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True,
        )

        st.markdown("#### Complete Store Ranking")

        display_columns = [
            "rank",
            "store_nbr",
            "total_predicted_sales",
            "average_record_sales",
            "forecast_records",
            "forecast_days",
            "product_families",
            "sales_share_percent",
        ]

        store_display = store_summary[display_columns].copy()
        store_display = store_display.round(2)

        st.dataframe(
            store_display,
            use_container_width=True,
            hide_index=True,
        )

        make_download(
            store_display,
            "store_performance_analysis.csv",
        )

        st.markdown("#### Store Performance Insights")

        st.markdown(
            f"""
            <div class="insight-card">
                <b>Highest forecast:</b>
                Store {int(top_store['store_nbr'])}
                with {format_number(top_store['total_predicted_sales'])}
                predicted sales.
            </div>

            <div class="insight-card">
                <b>Lowest forecast:</b>
                Store {int(lowest_store['store_nbr'])}
                with {format_number(lowest_store['total_predicted_sales'])}
                predicted sales.
            </div>

            <div class="insight-card">
                <b>Average store forecast:</b>
                {format_number(store_summary['total_predicted_sales'].mean())}
                predicted sales per store.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.caption(
            "Store rankings are based on model-generated forecasts, "
            "not actual observed sales.",
        )
