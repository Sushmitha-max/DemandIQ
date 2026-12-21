from datetime import date
from contextlib import nullcontext
from pathlib import Path

import pandas as pd
import pytest

import src.ui.filters as filters
import src.data.forecast_loader as forecast_loader
import src.data.family_mapping as family_mapping
from src.ui.filters import (
    ALL_FAMILIES,
    ALL_STORES,
    apply_family_ranking_filters,
    apply_forecast_filters,
    apply_store_ranking_filters,
    get_filter_options,
    initialize_filter_state,
    normalize_date_selection,
    reset_filters,
)


class FakeSessionState(dict):
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as error:
            raise AttributeError(key) from error

    def __setattr__(self, key, value):
        self[key] = value


START = date(2024, 1, 1)
END = date(2024, 1, 3)


@pytest.mark.parametrize(
    ("start", "end", "store", "family", "expected_sales"),
    [
        (START, END, ALL_STORES, ALL_FAMILIES, [10.0, 20.0, 30.0, 50.0]),
        (START, date(2024, 1, 1), ALL_STORES, ALL_FAMILIES, [10.0, 20.0]),
        (START, END, 1, ALL_FAMILIES, [10.0, 30.0]),
        (START, END, ALL_STORES, "Beta", [20.0, 30.0]),
        (date(2024, 1, 2), END, 2, "Alpha", [50.0]),
        (date(2024, 1, 2), date(2024, 1, 2), ALL_STORES, ALL_FAMILIES, [30.0]),
        (END, START, ALL_STORES, ALL_FAMILIES, []),
        (START, END, 99, ALL_FAMILIES, []),
    ],
)
def test_filter_combinations(
    forecast_data,
    start,
    end,
    store,
    family,
    expected_sales,
):
    result = apply_forecast_filters(
        forecast_data,
        start,
        end,
        store,
        family,
    )

    assert sorted(result["predicted_sales"].tolist()) == sorted(expected_sales)


def test_filter_options_and_default_applied_state(forecast_data, date_range, monkeypatch):
    state = FakeSessionState()
    monkeypatch.setattr(filters.st, "session_state", state)

    minimum_date, maximum_date, stores, families = get_filter_options(
        forecast_data
    )
    initialize_filter_state(minimum_date, maximum_date)

    assert (minimum_date, maximum_date) == date_range
    assert stores == [1, 2]
    assert families == ["Alpha", "Beta"]
    assert state.applied_start_date == minimum_date
    assert state.applied_end_date == maximum_date
    assert state.applied_store == ALL_STORES
    assert state.applied_family == ALL_FAMILIES


def test_normalizes_single_date_selection(date_range):
    selected = date(2024, 1, 2)

    assert normalize_date_selection(selected, *date_range) == (selected, selected)
    assert normalize_date_selection((selected,), *date_range) == (
        selected,
        selected,
    )


def test_reset_restores_widget_and_applied_defaults(monkeypatch):
    state = FakeSessionState(
        date_filter=(date(2024, 1, 2), date(2024, 1, 2)),
        store_filter=2,
        family_filter="Beta",
        applied_start_date=date(2024, 1, 2),
        applied_end_date=date(2024, 1, 2),
        applied_store=2,
        applied_family="Beta",
    )
    monkeypatch.setattr(filters.st, "session_state", state)

    reset_filters(START, END)

    assert state.date_filter == (START, END)
    assert state.store_filter == ALL_STORES
    assert state.family_filter == ALL_FAMILIES
    assert state.applied_start_date == START
    assert state.applied_end_date == END
    assert state.applied_store == ALL_STORES
    assert state.applied_family == ALL_FAMILIES


def test_reversed_date_form_selection_keeps_last_applied_filters(
    forecast_data,
    monkeypatch,
):
    state = FakeSessionState(
        applied_start_date=START,
        applied_end_date=END,
        applied_store=ALL_STORES,
        applied_family=ALL_FAMILIES,
    )
    errors = []

    class SidebarStub:
        def form(self, *args, **kwargs):
            return nullcontext()

        def error(self, message):
            errors.append(message)

        def button(self, *args, **kwargs):
            return False

    monkeypatch.setattr(filters.st, "session_state", state)
    monkeypatch.setattr(filters.st, "sidebar", SidebarStub())
    monkeypatch.setattr(
        filters.st,
        "date_input",
        lambda *args, **kwargs: (END, START),
    )
    monkeypatch.setattr(
        filters.st,
        "selectbox",
        lambda label, options, **kwargs: options[0],
    )
    monkeypatch.setattr(
        filters.st,
        "form_submit_button",
        lambda *args, **kwargs: True,
    )

    result = filters.render_filters(forecast_data)

    assert len(result) == len(forecast_data)
    assert errors == ["Start date cannot be after end date."]


def test_app_handles_empty_applied_filter_without_rendering_a_page(monkeypatch):
    from streamlit.testing.v1 import AppTest

    sample = pd.DataFrame(
        {
            "sales_date": [pd.Timestamp("2024-01-01")],
            "store_nbr": [1],
            "product_family_id": [10],
            "predicted_sales": [12.0],
        }
    )
    monkeypatch.setattr(
        forecast_loader,
        "load_forecast_data",
        lambda: sample.copy(),
    )
    monkeypatch.setattr(
        family_mapping,
        "load_family_mapping",
        lambda: pd.DataFrame(
            columns=["product_family_id", "family_name"]
        ),
    )

    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = AppTest.from_file(str(app_path)).run()
    assert not app.exception

    app.session_state["applied_store"] = 999
    app.run()

    assert not app.exception
    assert any(
        "No forecast records match the selected filters" in warning.value
        for warning in app.warning
    )


@pytest.fixture
def independent_ranking_data():
    return pd.DataFrame(
        [
            {
                "sales_date": pd.Timestamp("2024-01-01"),
                "store_nbr": 1,
                "product_family_id": 10,
                "family_name": "Alpha",
                "predicted_sales": 10.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-01"),
                "store_nbr": 33,
                "product_family_id": 20,
                "family_name": "AUTOMOTIVE",
                "predicted_sales": 30.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-02"),
                "store_nbr": 33,
                "product_family_id": 10,
                "family_name": "Alpha",
                "predicted_sales": 20.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-02"),
                "store_nbr": 44,
                "product_family_id": 20,
                "family_name": "AUTOMOTIVE",
                "predicted_sales": 40.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-03"),
                "store_nbr": 44,
                "product_family_id": 10,
                "family_name": "Alpha",
                "predicted_sales": 50.0,
            },
        ]
    )


def test_store_selection_does_not_restrict_store_ranking(
    independent_ranking_data,
):
    result = apply_store_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 3),
        selected_family=ALL_FAMILIES,
    )

    assert sorted(result["store_nbr"].unique().tolist()) == [1, 33, 44]


def test_family_selection_does_not_restrict_family_ranking(
    independent_ranking_data,
):
    result = apply_family_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 3),
        selected_store=33,
    )

    assert sorted(result["family_name"].unique().tolist()) == [
        "AUTOMOTIVE",
        "Alpha",
    ]


def test_store_ranking_respects_product_family_filter(
    independent_ranking_data,
):
    result = apply_store_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 3),
        selected_family="Alpha",
    )

    assert sorted(result["store_nbr"].unique().tolist()) == [1, 33, 44]
    assert set(result["family_name"]) == {"Alpha"}


def test_family_ranking_respects_store_filter(
    independent_ranking_data,
):
    result = apply_family_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 3),
        selected_store=33,
    )

    assert set(result["store_nbr"]) == {33}
    assert sorted(result["family_name"].unique().tolist()) == [
        "AUTOMOTIVE",
        "Alpha",
    ]


def test_independent_rankings_respect_date_range(
    independent_ranking_data,
):
    store_result = apply_store_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 2),
        date(2024, 1, 2),
        selected_family=ALL_FAMILIES,
    )
    family_result = apply_family_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 2),
        date(2024, 1, 2),
        selected_store=ALL_STORES,
    )

    assert store_result["sales_date"].dt.date.unique().tolist() == [
        date(2024, 1, 2)
    ]
    assert family_result["sales_date"].dt.date.unique().tolist() == [
        date(2024, 1, 2)
    ]


def test_individual_store_still_respects_all_filters(
    independent_ranking_data,
):
    result = apply_forecast_filters(
        independent_ranking_data,
        date(2024, 1, 2),
        date(2024, 1, 3),
        selected_store=33,
        selected_family="Alpha",
    )

    assert result["store_nbr"].unique().tolist() == [33]
    assert result["family_name"].unique().tolist() == ["Alpha"]
    assert result["sales_date"].dt.date.unique().tolist() == [
        date(2024, 1, 2)
    ]


def test_individual_family_still_respects_all_filters(
    independent_ranking_data,
):
    result = apply_forecast_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 2),
        selected_store=33,
        selected_family="AUTOMOTIVE",
    )

    assert result["store_nbr"].unique().tolist() == [33]
    assert result["family_name"].unique().tolist() == ["AUTOMOTIVE"]
    assert result["sales_date"].dt.date.unique().tolist() == [
        date(2024, 1, 1)
    ]


def test_reset_restores_full_independent_rankings(
    independent_ranking_data,
):
    store_result = apply_store_ranking_filters(
        independent_ranking_data,
        START,
        END,
        selected_family=ALL_FAMILIES,
    )
    family_result = apply_family_ranking_filters(
        independent_ranking_data,
        START,
        END,
        selected_store=ALL_STORES,
    )

    assert sorted(store_result["store_nbr"].unique()) == [1, 33, 44]
    assert sorted(family_result["family_name"].unique()) == [
        "AUTOMOTIVE",
        "Alpha",
    ]


def test_single_entity_and_empty_ranking_scopes(
    independent_ranking_data,
):
    single_store = apply_store_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 1),
        selected_family="Alpha",
    )
    assert single_store["store_nbr"].nunique() == 1

    empty_store = apply_store_ranking_filters(
        independent_ranking_data,
        date(2024, 1, 1),
        date(2024, 1, 1),
        selected_family="Missing Family",
    )
    assert empty_store.empty
