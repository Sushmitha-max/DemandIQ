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
from src.models.validation import (
    VALIDATION_METADATA,
    load_feature_importance,
)


def format_number(value):
    return f"{value:,.0f}"


def format_millions(value):
    return f"{value:,.0f}"


def render_executive_overview(
    filtered_data,
    minimum_date=None,
    maximum_date=None,
    store_ranking_data=None,
    family_ranking_data=None,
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
    store_ranking_data = (
        filtered_data
        if store_ranking_data is None
        else store_ranking_data
    )
    family_ranking_data = (
        filtered_data
        if family_ranking_data is None
        else family_ranking_data
    )
    store_summary = store_forecast_totals(store_ranking_data)
    family_summary = product_family_forecast_totals(family_ranking_data)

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
        if len(store_summary) < 2:
            st.info(
                "Store ranking comparison requires at least "
                "two stores after filters."
            )
        else:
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
        if len(family_summary) < 2:
            st.info(
                "Product-family ranking comparison requires at least "
                "two families after filters."
            )
        else:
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

    st.markdown("#### Historical Model Validation")

    validation_col1, validation_col2, validation_col3, validation_col4 = (
        st.columns(4)
    )

    with validation_col1:
        show_metric("Validation MAE", f"{VALIDATION_METADATA['mae']:,.2f}")

    with validation_col2:
        show_metric("Validation RMSE", f"{VALIDATION_METADATA['rmse']:,.2f}")

    with validation_col3:
        show_metric("Validation WAPE", f"{VALIDATION_METADATA['wape']:.2f}%")

    with validation_col4:
        show_metric(
            "Validation Records",
            format_number(VALIDATION_METADATA["record_count"]),
        )

    st.caption(
        "Chronological holdout: "
        f"{VALIDATION_METADATA['validation_start'].strftime('%d %b %Y')} "
        "to "
        f"{VALIDATION_METADATA['validation_end'].strftime('%d %b %Y')}. "
        "These metrics describe historical validation, not current "
        "future-forecast accuracy."
    )

    st.markdown("#### Actual vs Predicted Sales")
    st.info(
        "The complete 28,512-record holdout actual/predicted series is not "
        "persisted in the project. "
        "`sales_predictions.csv` contains 1,000 records from 2013-01-01 to "
        "2015-09-29 and is not a substitute for the verified validation "
        "period. An actual-versus-predicted chart is not shown to avoid "
        "misrepresenting future forecast data or a partial sample."
    )

    st.markdown("#### Global Random Forest Feature Importance")
    if st.button(
        "Load Global Feature Importance",
        key="load_feature_importance",
    ):
        feature_importance, feature_error = load_feature_importance()

        if feature_error is not None:
            st.warning(
                "Feature importance unavailable: "
                f"{feature_error}"
            )
        elif feature_importance.empty:
            st.info("No feature-importance values are available.")
        else:
            top_features = feature_importance.head(10).sort_values(
                "importance",
                ascending=True,
            )
            fig = px.bar(
                top_features,
                x="importance",
                y="feature",
                orientation="h",
                title="Leading Global Feature Importance",
            )
            fig.update_traces(marker_color=ORANGE)
            fig.update_xaxes(title="Model Importance")
            fig.update_yaxes(title="")
            st.plotly_chart(
                style_chart(fig, 300, margin_left=150),
                use_container_width=True,
            )
            st.caption(
                "Feature importance shows global model dependence. "
                "It does not establish causation or a business driver."
            )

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
