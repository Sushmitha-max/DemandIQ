from datetime import date
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import src.pages.business_insights as business_insights
from src.pages.business_insights import (
    build_daily_recommendation,
    build_family_recommendation,
    build_family_ranking_chart,
    build_store_ranking_chart,
    build_store_recommendation,
    render_business_insights,
)
from src.ui.filters import (
    apply_family_ranking_filters,
    apply_forecast_filters,
    apply_store_ranking_filters,
)


FORBIDDEN_CLAIMS = [
    "stock-out",
    "required inventory",
    "supplier",
    "replenishment requirement",
    "profitability",
    "revenue increase",
    "caused by",
]


@pytest.fixture
def ranking_filter_data():
    return pd.DataFrame(
        [
            ("2024-01-01", 1, 10, "Alpha", 10.0),
            ("2024-01-01", 1, 20, "Beta", 11.0),
            ("2024-01-01", 2, 10, "Alpha", 20.0),
            ("2024-01-01", 2, 30, "Gamma", 21.0),
            ("2024-01-01", 3, 20, "Beta", 30.0),
            ("2024-01-01", 3, 30, "Gamma", 31.0),
            ("2024-01-02", 1, 10, "Alpha", 40.0),
            ("2024-01-02", 2, 20, "Beta", 50.0),
            ("2024-01-02", 3, 30, "Gamma", 60.0),
            ("2024-01-03", 1, 30, "Gamma", 70.0),
            ("2024-01-03", 2, 10, "Alpha", 80.0),
            ("2024-01-03", 3, 20, "Beta", 90.0),
        ],
        columns=[
            "sales_date",
            "store_nbr",
            "product_family_id",
            "family_name",
            "predicted_sales",
        ],
    ).assign(sales_date=lambda frame: pd.to_datetime(frame["sales_date"]))


def test_app_passes_independent_ranking_scopes_to_business_insights(
    ranking_filter_data,
    monkeypatch,
):
    import src.data.family_mapping as family_mapping
    import src.data.forecast_loader as forecast_loader

    monkeypatch.setattr(
        forecast_loader,
        "load_forecast_data",
        lambda: ranking_filter_data.copy(),
    )
    monkeypatch.setattr(
        family_mapping,
        "load_family_mapping",
        lambda: pd.DataFrame(
            columns=["product_family_id", "family_name"]
        ),
    )
    calls = []
    monkeypatch.setattr(
        business_insights,
        "render_business_insights",
        lambda filtered, stores, families: calls.append(
            (filtered.copy(), stores.copy(), families.copy())
        ),
    )

    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run(timeout=20)
    app.session_state["applied_start_date"] = date(2024, 1, 1)
    app.session_state["applied_end_date"] = date(2024, 1, 2)
    app.session_state["applied_store"] = 1
    app.session_state["applied_family"] = "Alpha"
    app.sidebar.radio[0].set_value("Business Insights")
    app = app.run(timeout=20)

    assert not app.exception
    assert len(calls) == 1
    filtered, stores, families = calls[0]

    assert set(filtered["store_nbr"]) == {1}
    assert set(filtered["family_name"]) == {"Alpha"}
    assert set(filtered["sales_date"].dt.date) == {
        date(2024, 1, 1),
        date(2024, 1, 2),
    }

    assert set(stores["family_name"]) == {"Alpha"}
    assert set(stores["store_nbr"]) == {1, 2}
    assert set(stores["sales_date"].dt.date) == {
        date(2024, 1, 1),
        date(2024, 1, 2),
    }

    assert set(families["store_nbr"]) == {1}
    assert set(families["family_name"]) == {"Alpha", "Beta"}
    assert set(families["sales_date"].dt.date) == {
        date(2024, 1, 1),
        date(2024, 1, 2),
    }


def test_business_insights_uses_ranking_data_only_for_ranking_charts(
    ranking_filter_data,
    stub_page_ui,
    monkeypatch,
):
    import streamlit as st

    start = date(2024, 1, 1)
    end = date(2024, 1, 2)
    filtered = apply_forecast_filters(
        ranking_filter_data,
        start,
        end,
        selected_store=1,
        selected_family="Alpha",
    )
    stores = apply_store_ranking_filters(
        ranking_filter_data,
        start,
        end,
        selected_family="Alpha",
    )
    families = apply_family_ranking_filters(
        ranking_filter_data,
        start,
        end,
        selected_store=1,
    )
    charts = []
    markdown = []
    metrics = []

    monkeypatch.setattr(
        st,
        "plotly_chart",
        lambda figure, **kwargs: charts.append(figure),
    )
    monkeypatch.setattr(
        st,
        "markdown",
        lambda value, **kwargs: markdown.append(value),
    )
    monkeypatch.setattr(st, "info", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        business_insights,
        "show_page_header",
        lambda *args, **kwargs: None,
    )
    monkeypatch.setattr(
        business_insights,
        "show_metric",
        lambda label, value: metrics.append((label, value)),
    )

    render_business_insights(filtered, stores, families)

    assert len(charts) == 2
    assert list(charts[0].data[0].y) == ["1", "2"]
    assert len(set(charts[0].data[0].y)) == 2
    assert list(charts[1].data[0].y) == ["Alpha", "Beta"]
    assert len(set(charts[1].data[0].y)) == 2
    assert ("Stores Analysed", "1") in metrics
    finding_text = " ".join(str(value) for value in markdown)
    assert "Store 1" in finding_text
    assert "Alpha" in finding_text


def test_store_recommendation_contains_finding_support_and_action():
    summary = pd.DataFrame(
        [
            {
                "store_nbr": 33,
                "total_predicted_sales": 250.0,
                "sales_share_percent": 25.0,
            }
        ]
    )

    recommendation = build_store_recommendation(summary)

    assert recommendation is not None
    assert "Store 33" in recommendation
    assert "250" in recommendation
    assert "25.0%" in recommendation
    assert "planning review" in recommendation


def test_family_recommendation_contains_concentration_evidence():
    summary = pd.DataFrame(
        [
            {
                "family_name": "AUTOMOTIVE",
                "total_predicted_sales": 300.0,
                "sales_share_percent": 60.0,
            },
            {
                "family_name": "BEAUTY",
                "total_predicted_sales": 200.0,
                "sales_share_percent": 40.0,
            },
        ]
    )

    recommendation = build_family_recommendation(summary)

    assert recommendation is not None
    assert "AUTOMOTIVE" in recommendation
    assert "60.0%" in recommendation
    assert "category-level planning review" in recommendation


def test_daily_recommendation_uses_anomaly_evidence():
    movement = pd.DataFrame(
        [
            {
                "sales_date": pd.Timestamp("2024-01-01"),
                "predicted_sales": 100.0,
                "previous_predicted_sales": None,
                "absolute_change": None,
                "percentage_change": None,
                "is_anomaly": False,
                "anomaly_threshold_percent": None,
            },
            {
                "sales_date": pd.Timestamp("2024-01-02"),
                "predicted_sales": 300.0,
                "previous_predicted_sales": 100.0,
                "absolute_change": 200.0,
                "percentage_change": 200.0,
                "is_anomaly": True,
                "anomaly_threshold_percent": 150.0,
            },
        ]
    )

    recommendation = build_daily_recommendation(movement)

    assert recommendation is not None
    assert "300" not in recommendation
    assert "200" in recommendation
    assert "200.0%" in recommendation
    assert "150.0%" in recommendation


def test_recommendations_do_not_make_unsupported_claims():
    store = pd.DataFrame(
        [
            {
                "store_nbr": 33,
                "total_predicted_sales": 250.0,
                "sales_share_percent": 25.0,
            }
        ]
    )
    family = pd.DataFrame(
        [
            {
                "family_name": "AUTOMOTIVE",
                "total_predicted_sales": 250.0,
                "sales_share_percent": 25.0,
            }
        ]
    )
    movement = pd.DataFrame(
        {
            "sales_date": pd.to_datetime(["2024-01-01"]),
            "predicted_sales": [250.0],
            "previous_predicted_sales": [None],
            "absolute_change": [None],
            "percentage_change": [None],
            "is_anomaly": [False],
            "anomaly_threshold_percent": [None],
        }
    )

    text = " ".join(
        [
            build_store_recommendation(store) or "",
            build_family_recommendation(family) or "",
            build_daily_recommendation(movement) or "",
        ]
    ).lower()

    for forbidden in FORBIDDEN_CLAIMS:
        assert forbidden not in text


def test_empty_recommendation_inputs_return_none():
    empty = pd.DataFrame(
        columns=[
            "store_nbr",
            "family_name",
            "total_predicted_sales",
            "sales_share_percent",
        ]
    )

    assert build_store_recommendation(empty) is None
    assert build_family_recommendation(empty) is None
    assert build_daily_recommendation(empty) is None


def test_store_ranking_chart_creates_ten_separate_bars_in_descending_order():
    summary = pd.DataFrame(
        {
            "store_nbr": list(range(20, 10, -1)),
            "total_predicted_sales": [
                1000 - index for index in range(10)
            ],
        }
    )

    fig = build_store_ranking_chart(summary)
    trace = fig.data[0]

    assert len(summary) == 10
    assert list(trace.y) == [
        "20", "19", "18", "17", "16", "15", "14", "13", "12", "11"
    ]
    assert list(trace.x) == [
        1000.0, 999.0, 998.0, 997.0, 996.0,
        995.0, 994.0, 993.0, 992.0, 991.0,
    ]
    assert trace.orientation == "h"
    assert "Store %{y}" in trace.hovertemplate


def test_family_ranking_chart_handles_fewer_than_ten_entities():
    summary = pd.DataFrame(
        {
            "family_name": ["PRODUCE", "DAIRY", "BEVERAGES"],
            "total_predicted_sales": [300.0, 200.0, 100.0],
        }
    )

    fig = build_family_ranking_chart(summary)
    trace = fig.data[0]

    assert list(trace.y) == ["PRODUCE", "DAIRY", "BEVERAGES"]
    assert list(trace.x) == [300.0, 200.0, 100.0]
    assert trace.orientation == "h"
    assert "Product family: %{y}" in trace.hovertemplate


@pytest.mark.parametrize(
    ("builder", "entity_column", "sales_column"),
    [
        (build_store_ranking_chart, "store_nbr", "total_predicted_sales"),
        (
            build_family_ranking_chart,
            "family_name",
            "total_predicted_sales",
        ),
    ],
)
def test_ranking_charts_handle_empty_and_single_entity(
    builder,
    entity_column,
    sales_column,
):
    empty = pd.DataFrame(columns=[entity_column, sales_column])
    single = pd.DataFrame(
        {entity_column: ["One"], sales_column: [12.5]}
    )

    empty_trace = builder(empty).data[0]
    single_trace = builder(single).data[0]

    assert list(empty_trace.y) == []
    assert list(single_trace.y) == ["One"]
    assert list(single_trace.x) == [12.5]
