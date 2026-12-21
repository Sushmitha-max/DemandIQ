import pandas as pd
import numpy as np


def daily_forecast_summary(data):
    """Return the existing daily sum of predicted sales."""

    return (
        data.groupby("sales_date", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("sales_date")
    )


def store_forecast_totals(data):
    """Return the existing store-only summary used by overview pages."""

    return (
        data.groupby("store_nbr", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )


def product_family_forecast_totals(data):
    """Return the existing family-name summary used by overview pages."""

    return (
        data.groupby("family_name", as_index=False)
        ["predicted_sales"]
        .sum()
        .sort_values("predicted_sales", ascending=False)
    )


def aggregate_store_performance(data):
    """Build the existing Store Performance summary."""

    store_summary = (
        data.groupby("store_nbr")
        .agg(
            total_predicted_sales=("predicted_sales", "sum"),
            average_record_sales=("predicted_sales", "mean"),
            forecast_records=("predicted_sales", "count"),
            forecast_days=("sales_date", "nunique"),
            product_families=("family_name", "nunique"),
        )
        .reset_index()
    )

    store_summary = store_summary.sort_values(
        "total_predicted_sales",
        ascending=False,
    )

    store_summary["rank"] = range(
        1,
        len(store_summary) + 1,
    )

    return add_sales_share(
        store_summary,
        "total_predicted_sales",
    )


def aggregate_product_family_performance(data):
    """Build the existing Product Family Analysis summary."""

    family_summary = (
        data.groupby(
            ["product_family_id", "family_name"]
        )
        .agg(
            total_predicted_sales=("predicted_sales", "sum"),
            average_record_sales=("predicted_sales", "mean"),
            forecast_records=("predicted_sales", "count"),
            forecast_days=("sales_date", "nunique"),
            stores=("store_nbr", "nunique"),
        )
        .reset_index()
    )

    family_summary = family_summary.sort_values(
        "total_predicted_sales",
        ascending=False,
    )

    family_summary["rank"] = range(
        1,
        len(family_summary) + 1,
    )

    return add_sales_share(
        family_summary,
        "total_predicted_sales",
    )


def add_sales_share(summary, total_column):
    """Add the existing percentage share safely for zero totals."""

    result = summary.copy()
    total_sales = result[total_column].sum()

    if pd.isna(total_sales) or total_sales == 0:
        result["sales_share_percent"] = 0.0
    else:
        result["sales_share_percent"] = (
            result[total_column] / total_sales * 100
        )

    return result


def rank_summary(summary, total_column):
    """Assign ranks in current descending total-sales order."""

    result = summary.sort_values(
        total_column,
        ascending=False,
    ).copy()
    result["rank"] = range(
        1,
        len(result) + 1,
    )
    return result


def store_contribution_summary(data):
    """Return store totals with safely calculated forecast sales shares."""

    return aggregate_store_performance(data)


def product_family_contribution_summary(data):
    """Return family totals with safely calculated forecast sales shares."""

    return aggregate_product_family_performance(data)


def calculate_daily_forecast_changes(daily_summary):
    """Add previous-day absolute and percentage forecast movements."""

    if daily_summary is None or daily_summary.empty:
        result = pd.DataFrame(
            columns=[
                "sales_date",
                "predicted_sales",
                "previous_predicted_sales",
                "absolute_change",
                "percentage_change",
                "is_anomaly",
                "anomaly_threshold_percent",
            ]
        )
        return result

    result = daily_summary.copy()
    result = result.sort_values("sales_date").reset_index(drop=True)
    result["previous_predicted_sales"] = (
        result["predicted_sales"].shift(1)
    )
    result["absolute_change"] = (
        result["predicted_sales"]
        - result["previous_predicted_sales"]
    )

    previous = result["previous_predicted_sales"]
    near_zero_previous = previous.abs() <= 1e-9
    valid_percentage = previous.notna() & ~near_zero_previous

    result["percentage_change"] = np.nan
    result.loc[valid_percentage, "percentage_change"] = (
        result.loc[valid_percentage, "absolute_change"]
        / previous.loc[valid_percentage].abs()
        * 100
    )

    absolute_percentages = (
        result["percentage_change"]
        .dropna()
        .abs()
    )

    if len(absolute_percentages) < 4:
        threshold = np.nan
    else:
        median = absolute_percentages.median()
        mad = (absolute_percentages - median).abs().median()
        threshold = median + (3 * 1.4826 * mad)

    result["anomaly_threshold_percent"] = threshold
    result["is_anomaly"] = (
        result["percentage_change"].notna()
        & result["percentage_change"].abs().ge(threshold)
        if pd.notna(threshold)
        else False
    )

    return result
