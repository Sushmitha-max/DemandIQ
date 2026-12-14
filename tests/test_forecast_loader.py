import pandas as pd
import pytest

from src.config.settings import FORECAST_REQUIRED_COLUMNS
from src.data.forecast_loader import (
    ForecastDataError,
    load_forecast_data,
)


def _write_csv(tmp_path, rows, columns=None):
    data = pd.DataFrame(rows, columns=columns)
    path = tmp_path / "forecasts.csv"
    data.to_csv(path, index=False)
    return path


def _valid_row(**overrides):
    row = {
        "sales_date": "2024-01-01",
        "store_nbr": "2",
        "product_family_id": "20",
        "predicted_sales": "12.5",
        "source": "fixture",
    }
    row.update(overrides)
    return row


def test_loads_valid_data_without_dropping_source_columns(tmp_path):
    path = _write_csv(
        tmp_path,
        [
            _valid_row(sales_date="2024-01-02"),
            _valid_row(sales_date="2024-01-01", store_nbr="1"),
        ],
    )

    result = load_forecast_data(path)

    assert len(result) == 2
    assert result["sales_date"].tolist() == list(
        pd.to_datetime(["2024-01-01", "2024-01-02"])
    )
    assert result["store_nbr"].dtype == "int64"
    assert result["product_family_id"].dtype == "int64"
    assert result["predicted_sales"].dtype == "float64"
    assert result["source"].tolist() == ["fixture", "fixture"]


def test_missing_forecast_file_raises_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError, match="Forecast file not found"):
        load_forecast_data(tmp_path / "missing.csv")


def test_zero_byte_forecast_file_raises_empty_data_error(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")

    with pytest.raises(pd.errors.EmptyDataError):
        load_forecast_data(path)


def test_header_only_forecast_file_returns_empty_dataframe(tmp_path):
    path = _write_csv(
        tmp_path,
        [],
        columns=FORECAST_REQUIRED_COLUMNS,
    )

    result = load_forecast_data(path)

    assert result.empty
    assert result.columns.tolist() == FORECAST_REQUIRED_COLUMNS


def test_missing_required_column_is_reported(tmp_path):
    columns = [
        column
        for column in FORECAST_REQUIRED_COLUMNS
        if column != "predicted_sales"
    ]
    path = _write_csv(
        tmp_path,
        [{"sales_date": "2024-01-01", "store_nbr": 1, "product_family_id": 2}],
        columns=columns,
    )

    with pytest.raises(ForecastDataError, match="predicted_sales"):
        load_forecast_data(path)


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("sales_date", "not-a-date"),
        ("store_nbr", "not-a-store"),
        ("product_family_id", "not-a-family"),
        ("predicted_sales", "not-a-number"),
    ],
)
def test_invalid_required_types_are_rejected(tmp_path, column, value):
    path = _write_csv(tmp_path, [_valid_row(**{column: value})])

    with pytest.raises(ForecastDataError, match="missing required values"):
        load_forecast_data(path)


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("sales_date", None),
        ("store_nbr", None),
        ("product_family_id", None),
        ("predicted_sales", None),
    ],
)
def test_missing_required_values_are_rejected(tmp_path, column, value):
    path = _write_csv(tmp_path, [_valid_row(**{column: value})])

    with pytest.raises(ForecastDataError, match="missing required values"):
        load_forecast_data(path)


def test_negative_predictions_are_rejected(tmp_path):
    path = _write_csv(tmp_path, [_valid_row(predicted_sales=-0.01)])

    with pytest.raises(ForecastDataError, match="negative predicted_sales"):
        load_forecast_data(path)


@pytest.mark.parametrize("value", [float("inf"), float("-inf")])
def test_non_finite_predictions_are_rejected(tmp_path, value):
    path = _write_csv(tmp_path, [_valid_row(predicted_sales=value)])

    with pytest.raises(ForecastDataError, match="non-finite predicted_sales"):
        load_forecast_data(path)


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("store_nbr", 1.5),
        ("product_family_id", 20.25),
    ],
)
def test_fractional_identifiers_are_rejected(tmp_path, column, value):
    path = _write_csv(tmp_path, [_valid_row(**{column: value})])

    with pytest.raises(
        ForecastDataError,
        match=f"non-integer values in {column}",
    ):
        load_forecast_data(path)


def test_duplicate_store_family_date_records_are_rejected(tmp_path):
    row = _valid_row()
    path = _write_csv(tmp_path, [row, row])

    with pytest.raises(
        ForecastDataError,
        match=r"duplicate store-family-date records \(1\)",
    ):
        load_forecast_data(path)
