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
    apply_forecast_filters,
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
