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
from src.pages.executive_overview import render_executive_overview
from src.pages.sales_forecast import render_sales_forecast
from src.pages.store_performance import render_store_performance
from src.pages.product_family import render_product_family
from src.pages.business_insights import render_business_insights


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
    render_executive_overview(
        filtered_data,
        minimum_date,
        maximum_date,
    )


# ============================================================
# 16. SALES FORECAST ANALYSIS
# ============================================================

elif page == "Sales Forecast Analysis":
    render_sales_forecast(filtered_data)


# ============================================================
# 17. STORE PERFORMANCE
# ============================================================

elif page == "Store Performance":
    render_store_performance(filtered_data)



# ============================================================
# 18. PRODUCT FAMILY ANALYSIS
# ============================================================

elif page == "Product Family Analysis":
    render_product_family(filtered_data)
# ============================================================
# 19. BUSINESS INSIGHTS
# ============================================================

elif page == "Business Insights":
    render_business_insights(filtered_data)


# ============================================================
# 20. FOOTER
# ============================================================
show_footer()

