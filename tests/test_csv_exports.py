from datetime import date
from io import BytesIO

import pandas as pd

from src.pages.product_family import render_product_family
from src.pages.sales_forecast import render_sales_forecast
from src.pages.store_performance import render_store_performance
from src.ui.filters import ALL_FAMILIES, apply_forecast_filters


def _filtered_records(forecast_data):
    return apply_forecast_filters(
        forecast_data,
        date(2024, 1, 1),
        date(2024, 1, 2),
        selected_store=1,
        selected_family=ALL_FAMILIES,
    )


def _read_export(downloads, expected_filename, expected_columns):
    assert len(downloads) == 1
    download = downloads[0]
    assert download["file_name"] == expected_filename
    assert download["mime"] == "text/csv"
    assert download["label"] == "Download CSV"

    exported = pd.read_csv(BytesIO(download["data"]))
    assert exported.columns.tolist() == expected_columns
    return exported


def test_daily_forecast_csv_export_uses_filtered_records(
    forecast_data,
    stub_page_ui,
    monkeypatch,
):
    import src.pages.sales_forecast as page

    monkeypatch.setattr(page, "show_metric", lambda *args: None)
    monkeypatch.setattr(page, "show_page_header", lambda *args: None)

    render_sales_forecast(_filtered_records(forecast_data))

    result = _read_export(
        stub_page_ui,
        "daily_forecast_analysis.csv",
        ["sales_date", "predicted_sales"],
    )
    assert result["sales_date"].tolist() == ["2024-01-01", "2024-01-02"]
    assert result["predicted_sales"].tolist() == [10.0, 30.0]


def test_store_performance_csv_export_schema_and_values(
    forecast_data,
    stub_page_ui,
    monkeypatch,
):
    import src.pages.store_performance as page

    monkeypatch.setattr(page, "show_metric", lambda *args: None)
    monkeypatch.setattr(page, "show_page_header", lambda *args: None)

    render_store_performance(_filtered_records(forecast_data))

    result = _read_export(
        stub_page_ui,
        "store_performance_analysis.csv",
        [
            "rank",
            "store_nbr",
            "total_predicted_sales",
            "average_record_sales",
            "forecast_records",
            "forecast_days",
            "product_families",
            "sales_share_percent",
        ],
    )
    assert result["store_nbr"].tolist() == [1]
    assert result["total_predicted_sales"].tolist() == [40.0]
    assert result["forecast_records"].tolist() == [2]
    assert result["sales_share_percent"].tolist() == [100.0]


def test_product_family_csv_export_schema_and_values(
    forecast_data,
    stub_page_ui,
    monkeypatch,
):
    import src.pages.product_family as page

    monkeypatch.setattr(page, "show_metric", lambda *args: None)
    monkeypatch.setattr(page, "show_page_header", lambda *args: None)

    render_product_family(_filtered_records(forecast_data))

    result = _read_export(
        stub_page_ui,
        "product_family_analysis.csv",
        [
            "rank",
            "product_family_id",
            "family_name",
            "total_predicted_sales",
            "average_record_sales",
            "forecast_records",
            "forecast_days",
            "stores",
            "sales_share_percent",
        ],
    )
    assert result["product_family_id"].tolist() == [20, 10]
    assert result["family_name"].tolist() == ["Beta", "Alpha"]
    assert result["total_predicted_sales"].tolist() == [30.0, 10.0]
    assert result["forecast_records"].tolist() == [1, 1]
