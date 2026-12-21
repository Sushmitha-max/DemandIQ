import json

import pandas as pd
import pytest

import src.ai.tools as tools
from src.ai.tools import (
    MAX_RANKING_RESULTS,
    ToolArgumentError,
    UnknownToolError,
    build_tool_context,
    execute_tool,
    get_tool_definitions,
    parse_tool_arguments,
)


@pytest.fixture
def tool_context(forecast_data):
    return build_tool_context(forecast_data)


def test_all_ten_allowlisted_tools_are_registered():
    expected_names = {
        "get_forecast_summary",
        "get_daily_forecast",
        "get_top_stores",
        "get_bottom_stores",
        "get_top_families",
        "get_bottom_families",
        "get_store_performance",
        "get_family_performance",
        "get_feature_importance",
        "get_validation_metrics",
    }

    definitions = get_tool_definitions()

    assert {
        definition["function"]["name"]
        for definition in definitions
    } == expected_names
    assert all(
        definition["function"]["parameters"]["additionalProperties"]
        is False
        for definition in definitions
    )


@pytest.mark.parametrize(
    ("tool_name", "expected_key"),
    [
        ("get_forecast_summary", "total_predicted_sales"),
        ("get_daily_forecast", "daily_forecast"),
        ("get_top_stores", "stores"),
        ("get_bottom_stores", "stores"),
        ("get_top_families", "families"),
        ("get_bottom_families", "families"),
        ("get_store_performance", "stores"),
        ("get_family_performance", "families"),
        ("get_validation_metrics", "metrics"),
    ],
)
def test_registered_data_tools_return_serializable_results(
    tool_context,
    tool_name,
    expected_key,
):
    result = execute_tool(tool_name, {}, tool_context)

    assert expected_key in result
    json.dumps(result, allow_nan=False)


def test_store_and_family_argument_performance_tools(tool_context):
    store = execute_tool(
        "get_store_performance",
        {"store_nbr": 1},
        tool_context,
    )
    family = execute_tool(
        "get_family_performance",
        {"family_name": "Alpha"},
        tool_context,
    )

    assert [row["store_nbr"] for row in store["stores"]] == [1]
    assert [row["family_name"] for row in family["families"]] == [
        "Alpha"
    ]


@pytest.mark.parametrize("invalid_store", [999, "1", True])
def test_invalid_store_ids_are_rejected(tool_context, invalid_store):
    with pytest.raises(ToolArgumentError, match="store_nbr"):
        execute_tool(
            "get_forecast_summary",
            {"store_nbr": invalid_store},
            tool_context,
        )


def test_invalid_family_name_is_rejected(tool_context):
    with pytest.raises(ToolArgumentError, match="family_name"):
        execute_tool(
            "get_forecast_summary",
            {"family_name": "Unknown"},
            tool_context,
        )


@pytest.mark.parametrize(
    "arguments",
    [
        {"start_date": "2024-01-03", "end_date": "2024-01-01"},
        {"start_date": "not-a-date"},
        {"start_date": "2023-12-31"},
    ],
)
def test_invalid_date_ranges_are_rejected(tool_context, arguments):
    with pytest.raises(ToolArgumentError):
        execute_tool("get_daily_forecast", arguments, tool_context)


@pytest.mark.parametrize("limit", [0, 11, "2", True])
def test_ranking_limit_must_be_an_integer_from_one_to_ten(
    tool_context,
    limit,
):
    with pytest.raises(ToolArgumentError, match="limit"):
        execute_tool(
            "get_top_stores",
            {"limit": limit},
            tool_context,
        )


def test_ranking_results_respect_requested_maximum(tool_context):
    result = execute_tool(
        "get_top_stores",
        {"limit": MAX_RANKING_RESULTS},
        tool_context,
    )

    assert len(result["stores"]) <= MAX_RANKING_RESULTS


def test_ranking_results_ignore_their_entity_filter_but_respect_others(
    forecast_data,
):
    context = build_tool_context(
        forecast_data,
        start_date=pd.Timestamp("2024-01-01").date(),
        end_date=pd.Timestamp("2024-01-02").date(),
        store_nbr=1,
        family_name="Beta",
    )

    stores = execute_tool("get_top_stores", {}, context)
    families = execute_tool("get_top_families", {}, context)

    assert {row["store_nbr"] for row in stores["stores"]} == {1, 2}
    assert {row["family_name"] for row in families["families"]} == {
        "Alpha",
        "Beta",
    }
    assert stores["scope"]["start_date"] == "2024-01-01"
    assert stores["scope"]["end_date"] == "2024-01-02"


def test_active_scope_is_respected_for_detail_tools(forecast_data):
    context = build_tool_context(
        forecast_data,
        start_date=pd.Timestamp("2024-01-02").date(),
        end_date=pd.Timestamp("2024-01-02").date(),
        store_nbr=1,
        family_name="Beta",
    )

    result = execute_tool("get_forecast_summary", {}, context)

    assert result["scope"]["record_count"] == 1
    assert result["total_predicted_sales"] == 30.0
    assert result["store_count"] == 1
    assert result["family_count"] == 1


def test_tool_filters_can_only_narrow_the_active_scope(tool_context):
    result = execute_tool(
        "get_daily_forecast",
        {"start_date": "2024-01-02", "end_date": "2024-01-02"},
        tool_context,
    )

    assert result["daily_forecast"] == [
        {
            "sales_date": "2024-01-02T00:00:00",
            "predicted_sales": 30.0,
        }
    ]


def test_empty_forecast_data_returns_safe_empty_results(forecast_data):
    context = build_tool_context(forecast_data.iloc[0:0])

    summary = execute_tool("get_forecast_summary", {}, context)
    daily = execute_tool("get_daily_forecast", {}, context)
    stores = execute_tool("get_top_stores", {}, context)

    assert summary["scope"]["record_count"] == 0
    assert summary["total_predicted_sales"] == 0.0
    assert daily["daily_forecast"] == []
    assert stores["stores"] == []


def test_context_uses_forecast_family_column_without_database_access():
    data = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(["2024-01-01"]),
            "store_nbr": [33],
            "product_family_id": [10],
            "family": ["AUTOMOTIVE"],
            "predicted_sales": [12.0],
        }
    )

    context = build_tool_context(data)

    assert context.forecast_data["family_name"].tolist() == [
        "AUTOMOTIVE"
    ]


def test_feature_importance_is_model_level_and_limited(
    tool_context,
    monkeypatch,
):
    importance = pd.DataFrame(
        {
            "feature": ["lag", "store"],
            "importance": [0.8, 0.2],
        }
    )
    monkeypatch.setattr(
        tools,
        "load_feature_importance",
        lambda: (importance, None),
    )

    result = execute_tool("get_feature_importance", {}, tool_context)

    assert result["available"]
    assert result["features"][0] == {
        "feature": "lag",
        "importance": 0.8,
    }
    assert "not causation" in result["interpretation"]


def test_unavailable_feature_importance_has_safe_result(
    tool_context,
    monkeypatch,
):
    monkeypatch.setattr(
        tools,
        "load_feature_importance",
        lambda: (pd.DataFrame(), "internal file detail"),
    )

    result = execute_tool("get_feature_importance", {}, tool_context)

    assert result == {
        "available": False,
        "message": "Global model feature importance is unavailable.",
    }


def test_validation_tool_reports_historical_holdout_metrics(tool_context):
    result = execute_tool("get_validation_metrics", {}, tool_context)

    assert result["period_type"] == "historical chronological holdout"
    assert result["validation_period"]["record_count"] == 28512
    assert result["metrics"]["wape_percent"] == 14.15
    assert "not future forecast accuracy" in result["note"]


def test_unknown_tool_names_are_rejected(tool_context):
    with pytest.raises(UnknownToolError, match="not registered"):
        execute_tool("run_sql", {}, tool_context)


@pytest.mark.parametrize(
    "raw_arguments",
    ["{bad json", "[]", None, 4],
)
def test_malformed_tool_arguments_are_rejected(raw_arguments):
    with pytest.raises(ToolArgumentError):
        parse_tool_arguments(raw_arguments)


def test_unregistered_arguments_are_rejected(tool_context):
    with pytest.raises(ToolArgumentError, match="Unsupported"):
        execute_tool(
            "get_forecast_summary",
            {"path": "C:\\\\"},
            tool_context,
        )
