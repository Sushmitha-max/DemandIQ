# ============================================================
# DemandIQ | SALES INTELLIGENCE & DEMAND FORECASTING
# Complete Streamlit Dashboard
# ============================================================

# ============================================================
# 1. CONFIGURATION
# ============================================================

from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.ui.theme import (
    apply_theme,
    BACKGROUND,
    CARD as CARD_BACKGROUND,
    BORDER as GRID_COLOR,
    ORANGE,
)
from src.ui.charts import style_chart
from src.ui.components import (
    show_metric,
    show_page_header,
    show_empty_message,
    make_download,
    show_footer,
)
from src.ui.navigation import render_navigation
from src.ui.filters import (
    get_filter_options,
    render_filters,
)


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"

FORECAST_FILE = DATA_DIR / "test_forecasts.csv"


st.set_page_config(
    page_title="DemandIQ | Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM STYLING
# ============================================================

apply_theme()


# ============================================================
# 3. LOAD FORECAST DATA
# ============================================================

@st.cache_data
def load_forecast_data():

    if not FORECAST_FILE.exists():
        raise FileNotFoundError(
            f"Forecast file not found: {FORECAST_FILE}"
        )

    data = pd.read_csv(FORECAST_FILE)

    required_columns = [
        "sales_date",
        "store_nbr",
        "product_family_id",
        "predicted_sales"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data["sales_date"] = pd.to_datetime(
        data["sales_date"],
        errors="coerce"
    )

    data["store_nbr"] = pd.to_numeric(
        data["store_nbr"],
        errors="coerce"
    )

    data["product_family_id"] = pd.to_numeric(
        data["product_family_id"],
        errors="coerce"
    )

    data["predicted_sales"] = pd.to_numeric(
        data["predicted_sales"],
        errors="coerce"
    )

    data = data.dropna(
        subset=required_columns
    ).copy()

    data = data[
        data["predicted_sales"] >= 0
    ].copy()

    data["store_nbr"] = data["store_nbr"].astype(int)
    data["product_family_id"] = (
        data["product_family_id"].astype(int)
    )

    data = data.sort_values("sales_date")

    return data


# ============================================================
# 4. LOAD PRODUCT FAMILY MAPPING
# ============================================================

@st.cache_data(ttl=3600)
def load_family_mapping():

    try:
        from src.data.mysql_connection import create_connection

        connection = create_connection()

        if connection is None:
            return pd.DataFrame(
                columns=["product_family_id", "family_name"]
            )

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT product_family_id, family_name
            FROM product_families
            ORDER BY product_family_id
            """
        )

        rows = cursor.fetchall()

        cursor.close()
        connection.close()

        mapping = pd.DataFrame(
            rows,
            columns=[
                "product_family_id",
                "family_name"
            ]
        )

        return mapping

    except Exception as error:

        st.warning(
            "Product family names could not be loaded from "
            f"MySQL. Using family IDs instead. Details: {error}"
        )

        return pd.DataFrame(
            columns=["product_family_id", "family_name"]
        )


# ============================================================
# 5. CHART THEME
# ============================================================


# ============================================================
# 6. LOAD APPLICATION DATA
# ============================================================

try:

    forecast_records = load_forecast_data()
    family_mapping = load_family_mapping()

    if not family_mapping.empty:

        family_mapping["product_family_id"] = (
            family_mapping["product_family_id"].astype(int)
        )

        forecast_records = forecast_records.merge(
            family_mapping,
            on="product_family_id",
            how="left"
        )

    if "family_name" not in forecast_records.columns:
        forecast_records["family_name"] = (
            "Family " +
            forecast_records["product_family_id"].astype(str)
        )

    forecast_records["family_name"] = (
        forecast_records["family_name"].fillna(
            "Family " +
            forecast_records["product_family_id"].astype(str)
        )
    )

except Exception as error:

    st.error(f"Unable to load DemandIQ data: {error}")
    st.stop()


if forecast_records.empty:

    st.error("The forecast dataset contains no usable records.")
    st.stop()


# ============================================================
# 7. HEADER AND NAVIGATION
# ============================================================

st.markdown(
    """
    <div class="dq-brand">
        <div class="dq-mark">D</div>
        <div>
            <div class="dq-brand-name">DemandIQ</div>
            <div class="dq-brand-sub">Retail Sales Intelligence &amp; Demand Forecasting</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

page = render_navigation()

(
    minimum_date,
    maximum_date,
    store_options,
    family_options,
) = get_filter_options(forecast_records)

st.markdown(
    '<div class="dq-note">FORECAST WORKSPACE &nbsp; • &nbsp; Model-generated estimates, not observed sales</div>',
    unsafe_allow_html=True
)

filtered_data = render_filters(forecast_records)


# ============================================================
# 13. SHARED FUNCTIONS
# ============================================================

def format_number(value):

    return f"{value:,.0f}"


def format_millions(value):

    return f"{value / 1_000_000:.2f}M"


def daily_summary(data):

    return (
        data.groupby("sales_date", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("sales_date")
    )


# ============================================================
# 14. EMPTY RESULT HANDLING
# ============================================================

if filtered_data.empty:

    show_page_header(
        "DemandIQ",
        "Sales Intelligence and Demand Forecasting"
    )

    show_empty_message()
    st.stop()


# ============================================================
# 15. EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":

    show_page_header(
        "Executive Overview",
        "A high-level view of forecasted sales performance."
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
            format_millions(total_sales)
        )

    with col2:
        show_metric(
            "Avg. Store–Family–Day Forecast",
            f"{average_sales:,.2f}"
        )

    with col3:
        show_metric(
            "Stores Analysed",
            format_number(total_stores)
        )

    with col4:
        show_metric(
            "Product Families",
            format_number(total_families)
        )

    st.markdown(
        '<div class="section-title">Daily Sales Forecast</div>',
        unsafe_allow_html=True
    )

    daily = daily_summary(filtered_data)

    fig = px.line(
        daily,
        x="sales_date",
        y="predicted_sales",
        markers=True,
        title="Total Predicted Sales by Date"
    )

    fig.update_traces(
        line=dict(color=ORANGE, width=3),
        marker=dict(size=7)
    )

    fig.update_yaxes(title="Predicted Sales")
    fig.update_xaxes(title="Date")

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    store_summary = (
        filtered_data.groupby("store_nbr", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )

    family_summary = (
        filtered_data.groupby("family_name", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )

    with col1:

        st.markdown("#### Top 10 Stores")

        top_stores = store_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True
        ).copy()
        top_stores["store_nbr"] = top_stores["store_nbr"].astype(str)

        fig = px.bar(
            top_stores,
            x="predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Top Performing Stores"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 300),
            use_container_width=True
        )

    with col2:

        st.markdown("#### Top 10 Product Families")

        top_families = family_summary.head(10).sort_values(
            "predicted_sales",
            ascending=True
        )

        fig = px.bar(
            top_families,
            x="predicted_sales",
            y="family_name",
            orientation="h",
            title="Top Product Families"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 300),
            use_container_width=True
        )

    with st.expander("Forecast summary and dataset coverage", expanded=False):
        summary = pd.DataFrame({
            "Metric": ["Forecast Period", "Forecast Days", "Total Stores", "Product Families", "Total Forecast Records", "Total Predicted Sales"],
            "Value": [f"{minimum_date} to {maximum_date}", total_days, total_stores, total_families, len(filtered_data), format_number(total_sales)]
        })
        st.dataframe(summary, use_container_width=True, hide_index=True)


# ============================================================
# 16. SALES FORECAST ANALYSIS
# ============================================================

elif page == "Sales Forecast Analysis":

    show_page_header(
        "Sales Forecast Analysis",
        "Explore forecast trends across the selected period."
    )

    daily = daily_summary(filtered_data)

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
            format_millions(total_sales)
        )

    with col2:
        show_metric(
            "Average Daily Forecast",
            format_number(average_daily_sales)
        )

    with col3:
        show_metric(
            "Highest Forecast Day",
            highest_day["sales_date"].strftime("%d %b %Y")
        )

    with col4:
        show_metric(
            "Forecast Days",
            format_number(len(daily))
        )

    st.markdown(
        '<div class="section-title">Forecast Trend</div>',
        unsafe_allow_html=True
    )

    fig = px.line(
        daily,
        x="sales_date",
        y="predicted_sales",
        markers=True,
        title="Daily Predicted Sales"
    )

    fig.update_traces(
        line=dict(color=ORANGE, width=3),
        marker=dict(size=7)
    )

    st.plotly_chart(
        style_chart(fig, 340),
        use_container_width=True
    )

    with st.expander("Daily forecast details and CSV export", expanded=False):
        daily_display = daily.copy()
        daily_display["sales_date"] = daily_display["sales_date"].dt.strftime("%Y-%m-%d")
        daily_display["predicted_sales"] = daily_display["predicted_sales"].round(2)
        st.dataframe(daily_display, use_container_width=True, hide_index=True)
        make_download(daily_display, "daily_forecast_analysis.csv")

    with st.expander("Forecast distribution", expanded=False):
        fig = px.histogram(filtered_data, x="predicted_sales", nbins=50, title="Distribution of Predicted Sales")
        fig.update_traces(marker_color=ORANGE)
        st.plotly_chart(style_chart(fig, 300), use_container_width=True)

    st.caption(
        "These values are model-generated forecasts, not observed "
        "actual sales."
    )


# ============================================================
# 17. STORE PERFORMANCE
# ============================================================

elif page == "Store Performance":

    show_page_header(
        "Store Performance",
        "Compare forecasted sales across stores."
    )

    store_summary = (
        filtered_data.groupby("store_nbr")
        .agg(
            total_predicted_sales=("predicted_sales", "sum"),
            average_record_sales=("predicted_sales", "mean"),
            forecast_records=("predicted_sales", "count"),
            forecast_days=("sales_date", "nunique"),
            product_families=("family_name", "nunique")
        )
        .reset_index()
    )

    store_summary = store_summary.sort_values(
        "total_predicted_sales",
        ascending=False
    )

    store_summary["rank"] = range(
        1,
        len(store_summary) + 1
    )

    total_store_sales = store_summary[
        "total_predicted_sales"
    ].sum()

    store_summary["sales_share_percent"] = (
        store_summary["total_predicted_sales"] /
        total_store_sales * 100
    )

    top_store = store_summary.iloc[0]

    lowest_store = store_summary.sort_values(
        "total_predicted_sales"
    ).iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Stores Analysed",
            format_number(len(store_summary))
        )

    with col2:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_store_sales)
        )

    with col3:
        show_metric(
            "Average Sales per Store",
            format_number(
                store_summary["total_predicted_sales"].mean()
            )
        )

    with col4:
        show_metric(
            "Top Performing Store",
            f"Store {int(top_store['store_nbr'])}"
        )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Top 10 Stores")

        top_10 = store_summary.nlargest(
            10,
            "total_predicted_sales"
        ).sort_values(
            "total_predicted_sales",
            ascending=True
        ).copy()
        top_10["store_nbr"] = top_10["store_nbr"].astype(str)

        fig = px.bar(
            top_10,
            x="total_predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Top 10 Stores"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True
        )

    with col2:

        st.markdown("#### Bottom 10 Stores")

        bottom_10 = store_summary.nsmallest(
            10,
            "total_predicted_sales"
        ).sort_values(
            "total_predicted_sales",
            ascending=True
        ).copy()
        bottom_10["store_nbr"] = bottom_10["store_nbr"].astype(str)

        fig = px.bar(
            bottom_10,
            x="total_predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Bottom 10 Stores"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True
        )

    with st.expander("Detailed store analysis, rankings and insights", expanded=False):
        st.markdown("#### All Store Comparison")

        all_store_chart = store_summary.sort_values(
            "total_predicted_sales", ascending=False
        ).copy()
        all_store_chart["store_nbr"] = all_store_chart["store_nbr"].astype(str)
        fig = px.bar(
            all_store_chart,
            x="store_nbr",
            y="total_predicted_sales",
            title="Predicted Sales by Store"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True
        )

        st.markdown("#### Individual Store Analysis")

        selected_store_detail = st.selectbox(
            "Choose a Store",
            sorted(store_summary["store_nbr"].unique()),
            format_func=lambda value: f"Store {value}"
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
                format_number(store_total)
            )

        with col2:
            show_metric(
                "Avg. Store–Family–Day Forecast",
                f"{store_average:,.2f}"
            )

        with col3:
            show_metric(
                "Forecast Days",
                format_number(store_days)
            )

        store_daily = daily_summary(individual_store)

        fig = px.line(
            store_daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title=f"Daily Forecast — Store {selected_store_detail}"
        )

        fig.update_traces(
            line=dict(color=ORANGE, width=3)
        )

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True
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
            "sales_share_percent"
        ]

        store_display = store_summary[display_columns].copy()

        store_display = store_display.round(2)

        st.dataframe(
            store_display,
            use_container_width=True,
            hide_index=True
        )

        make_download(
            store_display,
            "store_performance_analysis.csv"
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
            unsafe_allow_html=True
        )

        st.caption(
            "Store rankings are based on model-generated forecasts, "
            "not actual observed sales."
        )



# ============================================================
# 18. PRODUCT FAMILY ANALYSIS
# ============================================================

elif page == "Product Family Analysis":

    show_page_header(
        "Product Family Analysis",
        "Understand forecasted demand across product categories."
    )

    family_summary = (
        filtered_data.groupby(
            ["product_family_id", "family_name"]
        )
        .agg(
            total_predicted_sales=("predicted_sales", "sum"),
            average_record_sales=("predicted_sales", "mean"),
            forecast_records=("predicted_sales", "count"),
            forecast_days=("sales_date", "nunique"),
            stores=("store_nbr", "nunique")
        )
        .reset_index()
    )

    family_summary = family_summary.sort_values(
        "total_predicted_sales",
        ascending=False
    )

    family_summary["rank"] = range(
        1,
        len(family_summary) + 1
    )

    total_family_sales = family_summary[
        "total_predicted_sales"
    ].sum()

    family_summary["sales_share_percent"] = (
        family_summary["total_predicted_sales"] /
        total_family_sales * 100
    )

    top_family = family_summary.iloc[0]

    lowest_family = family_summary.sort_values(
        "total_predicted_sales"
    ).iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric(
            "Families Analysed",
            format_number(len(family_summary))
        )

    with col2:
        show_metric(
            "Total Predicted Sales",
            format_millions(total_family_sales)
        )

    with col3:
        show_metric(
            "Average Sales per Family",
            format_number(
                family_summary["total_predicted_sales"].mean()
            )
        )

    with col4:
        show_metric(
            "Top Product Family",
            str(top_family["family_name"])
        )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Top 10 Product Families")

        top_families = family_summary.nlargest(
            10,
            "total_predicted_sales"
        ).sort_values(
            "total_predicted_sales",
            ascending=True
        )

        fig = px.bar(
            top_families,
            x="total_predicted_sales",
            y="family_name",
            orientation="h",
            title="Top 10 Product Families"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True
        )

    with col2:

        st.markdown("#### Bottom 10 Product Families")

        bottom_families = family_summary.nsmallest(
            10,
            "total_predicted_sales"
        ).sort_values(
            "total_predicted_sales",
            ascending=True
        )

        fig = px.bar(
            bottom_families,
            x="total_predicted_sales",
            y="family_name",
            orientation="h",
            title="Bottom 10 Product Families"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 330),
            use_container_width=True
        )

    with st.expander("Detailed product-family analysis, rankings and insights", expanded=False):
        st.markdown("#### Product Family Comparison")

        fig = px.bar(
            family_summary.sort_values(
                "total_predicted_sales",
                ascending=False
            ),
            x="family_name",
            y="total_predicted_sales",
            title="Predicted Sales by Product Family"
        )

        fig.update_traces(marker_color=ORANGE)

        fig.update_xaxes(
            tickangle=-45,
            title="Product Family"
        )

        st.plotly_chart(
            style_chart(fig, 350),
            use_container_width=True
        )

        st.markdown("#### Individual Product Family Analysis")

        selected_family_detail = st.selectbox(
            "Choose a Product Family",
            sorted(family_summary["family_name"].unique())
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
                format_number(family_total)
            )

        with col2:
            show_metric(
                "Avg. Store–Family–Day Forecast",
                f"{family_average:,.2f}"
            )

        with col3:
            show_metric(
                "Stores Selling Family",
                format_number(family_stores)
            )

        family_daily = daily_summary(individual_family)

        fig = px.line(
            family_daily,
            x="sales_date",
            y="predicted_sales",
            markers=True,
            title=f"Daily Forecast — {selected_family_detail}"
        )

        fig.update_traces(
            line=dict(color=ORANGE, width=3)
        )

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True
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
            "sales_share_percent"
        ]

        family_display = family_summary[display_columns].copy()

        family_display = family_display.round(2)

        st.dataframe(
            family_display,
            use_container_width=True,
            hide_index=True
        )

        make_download(
            family_display,
            "product_family_analysis.csv"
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
            unsafe_allow_html=True
        )

        st.caption(
            "Product family rankings are based on model-generated "
            "forecasts, not actual observed sales."
        )



# ============================================================
# 19. BUSINESS INSIGHTS
# ============================================================

elif page == "Business Insights":

    show_page_header(
        "Business Insights & Recommendations",
        "Translate forecast patterns into practical business observations."
    )

    total_sales = filtered_data["predicted_sales"].sum()

    daily = daily_summary(filtered_data)

    store_summary = (
        filtered_data.groupby("store_nbr", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )

    family_summary = (
        filtered_data.groupby("family_name", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )

    if daily.empty or store_summary.empty or family_summary.empty:

        show_empty_message()

    else:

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
                format_millions(total_sales)
            )

        with col2:
            show_metric(
                "Highest Forecast Day",
                best_day["sales_date"].strftime("%d %b %Y")
            )

        with col3:
            show_metric(
                "Stores Analysed",
                format_number(len(store_summary))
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
            unsafe_allow_html=True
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
            unsafe_allow_html=True
        )

        st.markdown("#### Store Forecast Comparison")

        fig = px.bar(
            store_summary.head(10).sort_values(
                "predicted_sales",
                ascending=True
            ).assign(store_nbr=lambda frame: frame["store_nbr"].astype(str)),
            x="predicted_sales",
            y="store_nbr",
            orientation="h",
            title="Top 10 Stores by Predicted Sales"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True
        )

        st.markdown("#### Product Family Forecast Comparison")

        fig = px.bar(
            family_summary.head(10).sort_values(
                "predicted_sales",
                ascending=True
            ),
            x="predicted_sales",
            y="family_name",
            orientation="h",
            title="Top 10 Product Families by Predicted Sales"
        )

        fig.update_traces(marker_color=ORANGE)

        st.plotly_chart(
            style_chart(fig, 320),
            use_container_width=True
        )

        st.warning(
            "Important: These insights are derived from model-generated "
            "forecasts for the test period. They are not confirmed actual "
            "sales results or causal business findings. Validate them "
            "against actual sales before making operational decisions."
        )


# ============================================================
# 20. FOOTER
# ============================================================
show_footer()

