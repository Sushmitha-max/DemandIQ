import pandas as pd
import streamlit as st
import math
from pathlib import Path

from src.config.settings import (
    FORECAST_FILE,
    FORECAST_REQUIRED_COLUMNS,
)


class ForecastDataError(ValueError):
    """Raised when forecast data cannot be used safely."""


def _describe_invalid_required_values(data):
    problems = []

    missing_counts = data[FORECAST_REQUIRED_COLUMNS].isna().sum()
    missing_columns = [
        column
        for column in FORECAST_REQUIRED_COLUMNS
        if missing_counts[column] > 0
    ]

    if missing_columns:
        details = ", ".join(
            f"{column}={int(missing_counts[column])}"
            for column in missing_columns
        )
        problems.append(f"missing required values ({details})")

    if "predicted_sales" in data.columns:
        negative_count = int(
            (data["predicted_sales"] < 0).sum()
        )
        if negative_count:
            problems.append(
                f"negative predicted_sales values ({negative_count})"
            )

        infinite_count = int(
            (
                data["predicted_sales"].dropna()
                .map(lambda value: not math.isfinite(value))
            ).sum()
        )
        if infinite_count:
            problems.append(
                f"non-finite predicted_sales values ({infinite_count})"
            )

    return problems


@st.cache_data
def load_forecast_data(
    forecast_file=FORECAST_FILE,
):
    """Load and validate the existing DemandIQ forecast CSV."""

    forecast_path = forecast_file
    if not hasattr(forecast_path, "exists"):
        forecast_path = Path(forecast_path)

    if not forecast_path.exists():
        raise FileNotFoundError(
            f"Forecast file not found: {forecast_path}"
        )

    data = pd.read_csv(forecast_path)

    missing_columns = [
        column
        for column in FORECAST_REQUIRED_COLUMNS
        if column not in data.columns
    ]
    if missing_columns:
        raise ForecastDataError(
            "Forecast data is missing required columns: "
            f"{missing_columns}"
        )

    original_columns = list(data.columns)

    data["sales_date"] = pd.to_datetime(
        data["sales_date"],
        errors="coerce",
    )
    data["store_nbr"] = pd.to_numeric(
        data["store_nbr"],
        errors="coerce",
    )
    data["product_family_id"] = pd.to_numeric(
        data["product_family_id"],
        errors="coerce",
    )
    data["predicted_sales"] = pd.to_numeric(
        data["predicted_sales"],
        errors="coerce",
    )

    problems = _describe_invalid_required_values(data)

    for column in ["store_nbr", "product_family_id"]:
        non_missing = data[column].dropna()
        if not non_missing.empty:
            non_finite_count = int(
                non_missing.map(
                    lambda value: not math.isfinite(value)
                ).sum()
            )
            if non_finite_count:
                problems.append(
                    f"non-finite values in {column} "
                    f"({non_finite_count})"
                )
                continue

            fractional = non_missing[
                non_missing != non_missing.round(0)
            ]
            if not fractional.empty:
                problems.append(
                    f"non-integer values in {column} "
                    f"({len(fractional)})"
                )

    duplicate_count = int(
        data.duplicated(
            subset=[
                "sales_date",
                "store_nbr",
                "product_family_id",
            ]
        ).sum()
    )
    if duplicate_count:
        problems.append(
            f"duplicate store-family-date records ({duplicate_count})"
        )

    if problems:
        raise ForecastDataError(
            "Forecast data quality errors: "
            + "; ".join(problems)
            + f". Source: {forecast_path}"
        )

    data["store_nbr"] = data["store_nbr"].astype("int64")
    data["product_family_id"] = (
        data["product_family_id"].astype("int64")
    )
    data["predicted_sales"] = (
        data["predicted_sales"].astype("float64")
    )

    data = data.sort_values("sales_date").reset_index(drop=True)

    if list(data.columns) != original_columns:
        raise ForecastDataError(
            "Forecast loader unexpectedly changed the original columns."
        )

    return data
