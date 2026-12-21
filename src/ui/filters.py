from datetime import date

import streamlit as st


ALL_STORES = "All Stores"
ALL_FAMILIES = "All Families"


def get_filter_options(forecast_data):
    """Get the existing available date, store and family options."""

    minimum_date = forecast_data["sales_date"].min().date()
    maximum_date = forecast_data["sales_date"].max().date()
    store_options = sorted(
        forecast_data["store_nbr"].unique().tolist()
    )
    family_options = sorted(
        forecast_data["family_name"].unique().tolist()
    )
    return (
        minimum_date,
        maximum_date,
        store_options,
        family_options,
    )


def initialize_filter_state(minimum_date, maximum_date):
    """Initialize the existing applied-filter session keys."""

    if "applied_start_date" not in st.session_state:
        st.session_state.applied_start_date = minimum_date
        st.session_state.applied_end_date = maximum_date
        st.session_state.applied_store = ALL_STORES
        st.session_state.applied_family = ALL_FAMILIES


def reset_filters(minimum_date, maximum_date):
    """Reset pending widgets and applied filters to full defaults."""

    st.session_state.date_filter = (
        minimum_date,
        maximum_date,
    )
    st.session_state.store_filter = ALL_STORES
    st.session_state.family_filter = ALL_FAMILIES

    st.session_state.applied_start_date = minimum_date
    st.session_state.applied_end_date = maximum_date
    st.session_state.applied_store = ALL_STORES
    st.session_state.applied_family = ALL_FAMILIES


def normalize_date_selection(selected_dates, minimum_date, maximum_date):
    """Normalize the Streamlit date_input result to start and end dates."""

    if isinstance(selected_dates, (tuple, list)):
        if len(selected_dates) == 2:
            start_date, end_date = selected_dates
        elif len(selected_dates) == 1:
            start_date = end_date = selected_dates[0]
        else:
            start_date = minimum_date
            end_date = maximum_date
    else:
        start_date = selected_dates
        end_date = selected_dates

    if hasattr(start_date, "date"):
        start_date = start_date.date()
    if hasattr(end_date, "date"):
        end_date = end_date.date()

    if not isinstance(start_date, date):
        start_date = minimum_date
    if not isinstance(end_date, date):
        end_date = maximum_date

    return start_date, end_date


def render_filters(forecast_data):
    """Render the existing filter form and return filtered forecast data."""

    (
        minimum_date,
        maximum_date,
        store_options,
        family_options,
    ) = get_filter_options(forecast_data)

    initialize_filter_state(minimum_date, maximum_date)

    with st.sidebar.form("dashboard_filter_form"):
        selected_dates = st.date_input(
            "Forecast Date Range",
            value=(minimum_date, maximum_date),
            min_value=minimum_date,
            max_value=maximum_date,
            key="date_filter",
        )

        selected_store = st.selectbox(
            "Select Store",
            [ALL_STORES] + store_options,
            key="store_filter",
        )

        selected_family = st.selectbox(
            "Select Product Family",
            [ALL_FAMILIES] + family_options,
            key="family_filter",
        )

        apply_filters = st.form_submit_button(
            "Apply Filters",
            use_container_width=True,
        )

    if apply_filters:
        start_date, end_date = normalize_date_selection(
            selected_dates,
            minimum_date,
            maximum_date,
        )

        if start_date > end_date:
            st.sidebar.error("Start date cannot be after end date.")
        else:
            st.session_state.applied_start_date = start_date
            st.session_state.applied_end_date = end_date
            st.session_state.applied_store = selected_store
            st.session_state.applied_family = selected_family

    st.sidebar.button(
        "Reset Filters",
        on_click=reset_filters,
        args=(minimum_date, maximum_date),
        use_container_width=True,
    )

    return apply_forecast_filters(
        forecast_data,
        st.session_state.applied_start_date,
        st.session_state.applied_end_date,
        st.session_state.applied_store,
        st.session_state.applied_family,
    )


def apply_forecast_filters(
    forecast_data,
    start_date,
    end_date,
    selected_store=ALL_STORES,
    selected_family=ALL_FAMILIES,
):
    """Apply the existing date, store and family filtering rules."""

    filtered_data = forecast_data.copy()

    start_date_value = start_date
    end_date_value = end_date
    if hasattr(start_date_value, "date"):
        start_date_value = start_date_value.date()
    if hasattr(end_date_value, "date"):
        end_date_value = end_date_value.date()

    filtered_data = filtered_data[
        (filtered_data["sales_date"].dt.date >= start_date_value)
        & (filtered_data["sales_date"].dt.date <= end_date_value)
    ]

    if selected_store != ALL_STORES:
        filtered_data = filtered_data[
            filtered_data["store_nbr"] == selected_store
        ]

    if selected_family != ALL_FAMILIES:
        filtered_data = filtered_data[
            filtered_data["family_name"] == selected_family
        ]

    return filtered_data


def apply_store_ranking_filters(
    forecast_data,
    start_date,
    end_date,
    selected_family=ALL_FAMILIES,
):
    """Apply date and family filters while ignoring the Store filter."""

    return apply_forecast_filters(
        forecast_data,
        start_date,
        end_date,
        selected_store=ALL_STORES,
        selected_family=selected_family,
    )


def apply_family_ranking_filters(
    forecast_data,
    start_date,
    end_date,
    selected_store=ALL_STORES,
):
    """Apply date and store filters while ignoring the Family filter."""

    return apply_forecast_filters(
        forecast_data,
        start_date,
        end_date,
        selected_store=selected_store,
        selected_family=ALL_FAMILIES,
    )
