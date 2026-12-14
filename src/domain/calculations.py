import pandas as pd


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
