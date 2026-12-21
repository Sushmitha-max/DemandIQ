import pandas as pd
import pytest

from src.models.validation import (
    FUTURE_FORECAST_START,
    VALIDATION_METADATA,
    aggregate_validation_comparison,
    calculate_mae,
    calculate_rmse,
    calculate_wape,
    load_feature_importance,
    validate_comparison_data,
    validate_matching_values,
)


def test_mae_calculation():
    assert calculate_mae([1, 2, 3], [2, 2, 1]) == pytest.approx(1)


def test_rmse_calculation():
    assert calculate_rmse([1, 2, 3], [2, 2, 1]) == pytest.approx(
        (5 / 3) ** 0.5,
    )


def test_wape_calculation():
    assert calculate_wape([100, 200], [80, 240]) == pytest.approx(
        20,
    )


def test_wape_zero_actual_values_are_safe():
    assert calculate_wape([0, 0], [0, 0]) == 0.0
    assert calculate_wape([0, 0], [1, 0]) is None


def test_matching_record_count_is_required():
    with pytest.raises(ValueError, match="same record count"):
        validate_matching_values([1, 2], [1])


def test_validation_period_metadata():
    assert VALIDATION_METADATA["training_start"] == pd.Timestamp(
        "2013-01-29"
    )
    assert VALIDATION_METADATA["training_end"] == pd.Timestamp(
        "2017-07-30"
    )
    assert VALIDATION_METADATA["validation_start"] == pd.Timestamp(
        "2017-07-31"
    )
    assert VALIDATION_METADATA["validation_end"] == pd.Timestamp(
        "2017-08-15"
    )
    assert VALIDATION_METADATA["record_count"] == 28512
    assert VALIDATION_METADATA["mae"] == 66.11
    assert VALIDATION_METADATA["rmse"] == 222.49
    assert VALIDATION_METADATA["wape"] == 14.15


def test_valid_comparison_data_is_accepted_and_sorted():
    comparison = pd.DataFrame(
        {
            "sales_date": [
                "2017-08-15",
                "2017-07-31",
                "2017-08-01",
            ],
            "actual_sales": [30.0, 10.0, 20.0],
            "predicted_sales": [28.0, 12.0, 21.0],
        }
    )

    result = validate_comparison_data(comparison)

    assert result["sales_date"].tolist() == list(
        pd.to_datetime(
            ["2017-07-31", "2017-08-01", "2017-08-15"]
        )
    )
    assert len(result) == 3


def test_comparison_data_is_aggregated_by_date():
    comparison = pd.DataFrame(
        {
            "sales_date": [
                "2017-07-31",
                "2017-07-31",
                "2017-08-01",
            ],
            "actual_sales": [10.0, 20.0, 30.0],
            "predicted_sales": [12.0, 18.0, 31.0],
        }
    )

    result = aggregate_validation_comparison(comparison)

    assert result["actual_sales"].tolist() == [30.0, 30.0]
    assert result["predicted_sales"].tolist() == [30.0, 31.0]


def test_missing_comparison_data_is_rejected():
    with pytest.raises(ValueError, match="unavailable"):
        validate_comparison_data(None)

    with pytest.raises(ValueError, match="unavailable"):
        validate_comparison_data(pd.DataFrame())


def test_future_forecast_data_cannot_be_validation_actuals():
    comparison = pd.DataFrame(
        {
            "sales_date": [FUTURE_FORECAST_START],
            "actual_sales": [100.0],
            "predicted_sales": [95.0],
        }
    )

    with pytest.raises(ValueError, match="Future forecast data"):
        validate_comparison_data(comparison)


def test_comparison_outside_validation_period_is_rejected():
    comparison = pd.DataFrame(
        {
            "sales_date": ["2017-07-30"],
            "actual_sales": [100.0],
            "predicted_sales": [95.0],
        }
    )

    with pytest.raises(ValueError, match="outside"):
        validate_comparison_data(comparison)


def test_feature_names_and_importances_are_aligned_and_sorted(tmp_path):
    import joblib
    from types import SimpleNamespace

    model_path = tmp_path / "model.joblib"
    joblib.dump(
        {
            "model": SimpleNamespace(
                feature_importances_=__import__(
                    "numpy"
                ).array([0.1, 0.7, 0.2])
            ),
            "features": ["small", "largest", "middle"],
        },
        model_path,
    )

    result, error = load_feature_importance(model_path)

    assert error is None
    assert result["feature"].tolist() == [
        "largest",
        "middle",
        "small",
    ]
    assert result["importance"].tolist() == pytest.approx(
        [0.7, 0.2, 0.1]
    )


def test_feature_names_and_importance_counts_must_match(tmp_path):
    import joblib
    from types import SimpleNamespace

    model_path = tmp_path / "model.joblib"
    joblib.dump(
        {
            "model": SimpleNamespace(
                feature_importances_=__import__(
                    "numpy"
                ).array([0.5, 0.5])
            ),
            "features": ["only_one_feature"],
        },
        model_path,
    )

    result, error = load_feature_importance(model_path)

    assert result.empty
    assert "mismatched counts" in error


def test_missing_model_artifact_returns_safe_error(tmp_path):
    result, error = load_feature_importance(
        tmp_path / "missing.joblib"
    )

    assert result.empty
    assert "Trained model not found" in error
