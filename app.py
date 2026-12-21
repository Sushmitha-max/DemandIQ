# ============================================================
# DemandIQ | SALES INTELLIGENCE & DEMAND FORECASTING
# Complete Streamlit Dashboard
# ============================================================

# ============================================================
# 1. CONFIGURATION
# ============================================================

import streamlit as st

from src.ui.theme import apply_theme
from src.ui.components import (
    show_page_header,
    show_empty_message,
    show_footer,
)
from src.ui.navigation import render_navigation
from src.ui.filters import (
    ALL_FAMILIES,
    ALL_STORES,
    apply_family_ranking_filters,
    apply_store_ranking_filters,
    get_filter_options,
    render_filters,
)
from src.data.forecast_loader import load_forecast_data
from src.data.family_mapping import (
    load_family_mapping,
    merge_family_names,
)
from src.pages.executive_overview import render_executive_overview
from src.pages.sales_forecast import render_sales_forecast
from src.pages.store_performance import render_store_performance
from src.pages.product_family import render_product_family
from src.pages.business_insights import render_business_insights
from src.pages.ai_assistant import render_ai_assistant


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


try:
    forecast_records = load_forecast_data()
    family_mapping = load_family_mapping()
    forecast_records = merge_family_names(
        forecast_records,
        family_mapping,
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

st.sidebar.markdown(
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
    _store_options,
    _family_options,
) = get_filter_options(forecast_records)

filtered_data = render_filters(forecast_records)

st.sidebar.markdown(
    f'<div class="dq-filter-count">'
    f'Showing <b>{len(filtered_data):,}</b> of '
    f'<b>{len(forecast_records):,}</b> records'
    f'</div>',
    unsafe_allow_html=True,
)


if filtered_data.empty and page != "AI Assistant":
    show_page_header(
        "DemandIQ",
        "Sales Intelligence and Demand Forecasting",
    )
    show_empty_message()
    st.stop()


store_ranking_data = apply_store_ranking_filters(
    forecast_records,
    st.session_state.applied_start_date,
    st.session_state.applied_end_date,
    st.session_state.applied_family,
)

family_ranking_data = apply_family_ranking_filters(
    forecast_records,
    st.session_state.applied_start_date,
    st.session_state.applied_end_date,
    st.session_state.applied_store,
)


PAGE_RENDERERS = {
    "Executive Overview": lambda data: render_executive_overview(
        data,
        minimum_date,
        maximum_date,
        store_ranking_data,
        family_ranking_data,
    ),
    "Sales Forecast Analysis": render_sales_forecast,
    "Store Performance": lambda data: render_store_performance(
        data,
        store_ranking_data,
    ),
    "Product Family Analysis": lambda data: render_product_family(
        data,
        family_ranking_data,
    ),
    "Business Insights": lambda data: render_business_insights(
        data,
        store_ranking_data,
        family_ranking_data,
    ),
    "AI Assistant": lambda _data: render_ai_assistant(
        forecast_records,
        st.session_state.applied_start_date,
        st.session_state.applied_end_date,
        (
            None
            if st.session_state.applied_store == ALL_STORES
            else st.session_state.applied_store
        ),
        (
            None
            if st.session_state.applied_family == ALL_FAMILIES
            else st.session_state.applied_family
        ),
    ),
}

PAGE_RENDERERS[page](filtered_data)
show_footer()

