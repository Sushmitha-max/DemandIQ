from pathlib import Path
from functools import lru_cache

import numpy as np
import pandas as pd

from src.models.predict import load_model


VALIDATION_METADATA = {
    "training_start": pd.Timestamp("2013-01-29"),
    "training_end": pd.Timestamp("2017-07-30"),
    "validation_start": pd.Timestamp("2017-07-31"),
    "validation_end": pd.Timestamp("2017-08-15"),
    "record_count": 28512,
    "mae": 66.11,
    "rmse": 222.49,
    "wape": 14.15,
}

FUTURE_FORECAST_START = pd.Timestamp("2017-08-16")


def calculate_mae(actual, predicted):
    """Calculate mean absolute error for matching value sequences."""

    actual_values, predicted_values = validate_matching_values(
        actual,
        predicted,
    )
    return float(
        np.mean(np.abs(actual_values - predicted_values))
    )


def calculate_rmse(actual, predicted):
    """Calculate root mean squared error for matching value sequences."""

    actual_values, predicted_values = validate_matching_values(
        actual,
        predicted,
    )
    squared_errors = (
        actual_values - predicted_values
    ) ** 2
    return float(np.sqrt(np.mean(squared_errors)))


def calculate_wape(actual, predicted):
    """Calculate WAPE safely for matching value sequences."""

    actual_values, predicted_values = validate_matching_values(
        actual,
        predicted,
    )
    absolute_error = np.abs(actual_values - predicted_values).sum()
    absolute_actual = np.abs(actual_values).sum()

    if absolute_actual == 0:
        return 0.0 if absolute_error == 0 else None

    return float(absolute_error / absolute_actual * 100)


def validate_matching_values(actual, predicted):
    """Validate and convert actual/predicted sequences."""

    actual_values = np.asarray(actual, dtype="float64")
    predicted_values = np.asarray(predicted, dtype="float64")

    if actual_values.ndim != 1 or predicted_values.ndim != 1:
        raise ValueError("Actual and predicted values must be one-dimensional.")

    if actual_values.size == 0:
        raise ValueError("Validation values cannot be empty.")

    if actual_values.size != predicted_values.size:
        raise ValueError(
            "Actual and predicted values must contain the same record count."
        )

    if not np.isfinite(actual_values).all():
        raise ValueError("Actual validation values must be finite.")

    if not np.isfinite(predicted_values).all():
        raise ValueError("Predicted validation values must be finite.")

    return actual_values, predicted_values


def validate_comparison_data(comparison_data):
    """Validate persisted chronological holdout actual/predicted records."""

    if comparison_data is None or comparison_data.empty:
        raise ValueError("Complete validation comparison data is unavailable.")

    required_columns = [
        "sales_date",
        "actual_sales",
        "predicted_sales",
    ]
    missing_columns = [
        column
        for column in required_columns
        if column not in comparison_data.columns
    ]
    if missing_columns:
        raise ValueError(
            "Validation comparison data is missing columns: "
            f"{missing_columns}"
        )

    result = comparison_data.copy()
    result["sales_date"] = pd.to_datetime(
        result["sales_date"],
        errors="coerce",
    )
    result["actual_sales"] = pd.to_numeric(
        result["actual_sales"],
        errors="coerce",
    )
    result["predicted_sales"] = pd.to_numeric(
        result["predicted_sales"],
        errors="coerce",
    )

    if result[required_columns].isna().any().any():
        raise ValueError(
            "Validation comparison data contains missing required values."
        )

    if (result["sales_date"] >= FUTURE_FORECAST_START).any():
        raise ValueError(
            "Future forecast data cannot be used as validation actuals."
        )

    if (
        result["sales_date"].min()
        < VALIDATION_METADATA["validation_start"]
        or result["sales_date"].max()
        > VALIDATION_METADATA["validation_end"]
    ):
        raise ValueError(
            "Validation comparison data falls outside the verified "
            "chronological holdout period."
        )

    validate_matching_values(
        result["actual_sales"].to_numpy(),
        result["predicted_sales"].to_numpy(),
    )

    return result.sort_values("sales_date").reset_index(drop=True)


def aggregate_validation_comparison(comparison_data):
    """Aggregate genuine holdout values consistently by validation date."""

    validated = validate_comparison_data(comparison_data)
    return (
        validated.groupby("sales_date", as_index=False)
        .agg(
            actual_sales=("actual_sales", "sum"),
            predicted_sales=("predicted_sales", "sum"),
        )
        .sort_values("sales_date")
        .reset_index(drop=True)
    )


@lru_cache(maxsize=4)
def _load_feature_importance_cached(model_path_string=None):
    """Cache safe model-importance loading across dashboard reruns."""

    model_path = (
        Path(model_path_string)
        if model_path_string is not None
        else None
    )
    return _load_feature_importance(model_path)


def load_feature_importance(model_path=None):
    """Load and align Random Forest feature importance safely."""

    model_path_string = (
        str(model_path)
        if model_path is not None
        else None
    )
    return _load_feature_importance_cached(model_path_string)


def _load_feature_importance(model_path=None):
    """Load and align Random Forest feature importance safely."""

    try:
        if model_path is not None:
            import joblib

            path = Path(model_path)
            if not path.exists():
                raise FileNotFoundError(
                    f"Trained model not found: {path}"
                )
            model_artifact = joblib.load(path)
            model = model_artifact["model"]
            features = model_artifact["features"]
        else:
            model, features = load_model()

        importances = getattr(model, "feature_importances_", None)
        if importances is None:
            raise ValueError(
                "Loaded model does not expose feature_importances_."
            )

        if len(features) != len(importances):
            raise ValueError(
                "Feature names and importance values have mismatched counts."
            )

        importance_values = np.asarray(importances, dtype="float64")
        if not np.isfinite(importance_values).all():
            raise ValueError(
                "Feature importance values must be finite."
            )

        result = pd.DataFrame(
            {
                "feature": list(features),
                "importance": importance_values,
            }
        )
        return (
            result.sort_values(
                "importance",
                ascending=False,
            ).reset_index(drop=True),
            None,
        )
    except Exception as error:
        return pd.DataFrame(
            columns=["feature", "importance"]
        ), str(error)
