import pandas as pd
import pytest

from src.domain.calculations import (
    add_sales_share,
    aggregate_product_family_performance,
    aggregate_store_performance,
    daily_forecast_summary,
    product_family_forecast_totals,
    rank_summary,
    store_forecast_totals,
)


def test_daily_summary_sums_and_sorts_by_date(forecast_data):
    result = daily_forecast_summary(forecast_data)

    assert result["sales_date"].tolist() == list(
        pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"])
    )
    assert result["predicted_sales"].tolist() == [30.0, 30.0, 50.0]


def test_store_and_family_totals_are_descending(forecast_data):
    stores = store_forecast_totals(forecast_data)
    families = product_family_forecast_totals(forecast_data)

    assert stores["store_nbr"].tolist() == [2, 1]
    assert stores["predicted_sales"].tolist() == [70.0, 40.0]
    assert families["family_name"].tolist() == ["Alpha", "Beta"]
    assert families["predicted_sales"].tolist() == [60.0, 50.0]


def test_store_performance_aggregates_rank_and_sales_share(forecast_data):
    result = aggregate_store_performance(forecast_data)

    assert result["store_nbr"].tolist() == [2, 1]
    assert result["rank"].tolist() == [1, 2]
    assert result["total_predicted_sales"].tolist() == [70.0, 40.0]
    assert result["forecast_records"].tolist() == [2, 2]
    assert result["forecast_days"].tolist() == [2, 2]
    assert result["product_families"].tolist() == [2, 2]
    assert result["sales_share_percent"].tolist() == pytest.approx(
        [70 / 110 * 100, 40 / 110 * 100]
    )


def test_family_performance_aggregates_rank_and_sales_share(forecast_data):
    result = aggregate_product_family_performance(forecast_data)

    assert result["family_name"].tolist() == ["Alpha", "Beta"]
    assert result["rank"].tolist() == [1, 2]
    assert result["total_predicted_sales"].tolist() == [60.0, 50.0]
    assert result["forecast_records"].tolist() == [2, 2]
    assert result["forecast_days"].tolist() == [2, 2]
    assert result["stores"].tolist() == [2, 2]
    assert result["sales_share_percent"].tolist() == pytest.approx(
        [60 / 110 * 100, 50 / 110 * 100]
    )


def test_rank_summary_orders_and_numbers_rows(forecast_data):
    source = pd.DataFrame(
        {"total": [10.0, 50.0, 30.0], "name": ["a", "b", "c"]}
    )

    result = rank_summary(source, "total")

    assert result["name"].tolist() == ["b", "c", "a"]
    assert result["rank"].tolist() == [1, 2, 3]
    assert "rank" not in source.columns


def test_zero_total_sales_share_is_zero():
    summary = pd.DataFrame({"total": [0.0, 0.0]})

    result = add_sales_share(summary, "total")

    assert result["sales_share_percent"].tolist() == [0.0, 0.0]


def test_empty_domain_summaries_return_empty_results(forecast_data):
    empty = forecast_data.iloc[0:0]

    assert daily_forecast_summary(empty).empty
    assert store_forecast_totals(empty).empty
    assert product_family_forecast_totals(empty).empty

    stores = aggregate_store_performance(empty)
    families = aggregate_product_family_performance(empty)
    assert stores.empty
    assert families.empty
    assert "rank" in stores.columns
    assert "sales_share_percent" in families.columns
