import pandas as pd
import pytest

from src.domain.calculations import (
    add_sales_share,
    aggregate_product_family_performance,
    aggregate_store_performance,
    calculate_daily_forecast_changes,
    daily_forecast_summary,
    product_family_forecast_totals,
    product_family_contribution_summary,
    rank_summary,
    store_contribution_summary,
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


def test_single_entity_ranking_sales_share_remains_correct(forecast_data):
    store = aggregate_store_performance(
        forecast_data[
            forecast_data["store_nbr"] == 1
        ]
    )
    family = aggregate_product_family_performance(
        forecast_data[
            forecast_data["family_name"] == "Alpha"
        ]
    )

    assert len(store) == 1
    assert store["rank"].tolist() == [1]
    assert store["sales_share_percent"].tolist() == [100.0]

    assert len(family) == 1
    assert family["rank"].tolist() == [1]
    assert family["sales_share_percent"].tolist() == [100.0]


def test_store_contribution_summary_calculates_shares(forecast_data):
    result = store_contribution_summary(forecast_data)

    assert result["store_nbr"].tolist() == [2, 1]
    assert result["total_predicted_sales"].tolist() == [70.0, 40.0]
    assert result["sales_share_percent"].tolist() == pytest.approx(
        [70 / 110 * 100, 40 / 110 * 100]
    )


def test_product_family_contribution_summary_calculates_shares(
    forecast_data,
):
    result = product_family_contribution_summary(forecast_data)

    assert result["family_name"].tolist() == ["Alpha", "Beta"]
    assert result["sales_share_percent"].tolist() == pytest.approx(
        [60 / 110 * 100, 50 / 110 * 100]
    )


def test_daily_forecast_changes_calculate_absolute_and_percentage_change():
    daily = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(
                ["2024-01-01", "2024-01-02", "2024-01-03"]
            ),
            "predicted_sales": [100.0, 125.0, 100.0],
        }
    )

    result = calculate_daily_forecast_changes(daily)

    assert result["absolute_change"].iloc[0] != result["absolute_change"].iloc[0]
    assert result["absolute_change"].iloc[1:].tolist() == [25.0, -25.0]
    assert result["percentage_change"].iloc[1:].tolist() == pytest.approx(
        [25.0, -20.0]
    )


def test_zero_previous_day_percentage_change_is_safe():
    daily = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(
                ["2024-01-01", "2024-01-02"]
            ),
            "predicted_sales": [0.0, 50.0],
        }
    )

    result = calculate_daily_forecast_changes(daily)

    assert pd.isna(result["percentage_change"].iloc[1])
    assert result["absolute_change"].iloc[1] == 50.0
    assert not bool(result["is_anomaly"].iloc[1])


def test_near_zero_previous_day_percentage_change_is_safe():
    daily = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(
                ["2024-01-01", "2024-01-02"]
            ),
            "predicted_sales": [1e-10, 50.0],
        }
    )

    result = calculate_daily_forecast_changes(daily)

    assert pd.isna(result["percentage_change"].iloc[1])


def test_daily_change_anomaly_uses_robust_percentage_threshold():
    daily = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(
                ["2024-01-01", "2024-01-02", "2024-01-03",
                 "2024-01-04", "2024-01-05"]
            ),
            "predicted_sales": [100.0, 110.0, 105.0, 300.0, 100.0],
        }
    )

    result = calculate_daily_forecast_changes(daily)
    anomalies = result[result["is_anomaly"]]

    assert anomalies["sales_date"].dt.strftime("%Y-%m-%d").tolist() == [
        "2024-01-04"
    ]
    assert anomalies["percentage_change"].iloc[0] == pytest.approx(
        185.71428571428572,
        rel=1e-6,
    )


def test_empty_and_single_record_movement_summaries():
    empty = pd.DataFrame(
        columns=["sales_date", "predicted_sales"]
    )
    empty_result = calculate_daily_forecast_changes(empty)
    assert empty_result.empty

    single = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(["2024-01-01"]),
            "predicted_sales": [25.0],
        }
    )
    single_result = calculate_daily_forecast_changes(single)

    assert len(single_result) == 1
    assert pd.isna(single_result["previous_predicted_sales"].iloc[0])
    assert pd.isna(single_result["percentage_change"].iloc[0])
    assert not bool(single_result["is_anomaly"].iloc[0])


def test_filtered_data_produces_scoped_contribution_summaries(
    forecast_data,
):
    filtered = forecast_data[
        (forecast_data["sales_date"] <= pd.Timestamp("2024-01-02"))
        & (forecast_data["family_name"] == "Beta")
    ]

    stores = store_contribution_summary(filtered)
    families = product_family_contribution_summary(filtered)

    assert stores["store_nbr"].tolist() == [1, 2]
    assert stores["sales_share_percent"].tolist() == pytest.approx(
        [60.0, 40.0]
    )
    assert families["family_name"].tolist() == ["Beta"]
    assert families["sales_share_percent"].tolist() == [100.0]
