from datetime import date

import pandas as pd
import pytest


@pytest.fixture
def forecast_data():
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
                "store_nbr": 2,
                "product_family_id": 20,
                "family_name": "Beta",
                "predicted_sales": 20.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-02"),
                "store_nbr": 1,
                "product_family_id": 20,
                "family_name": "Beta",
                "predicted_sales": 30.0,
            },
            {
                "sales_date": pd.Timestamp("2024-01-03"),
                "store_nbr": 2,
                "product_family_id": 10,
                "family_name": "Alpha",
                "predicted_sales": 50.0,
            },
        ]
    )


@pytest.fixture
def date_range():
    return date(2024, 1, 1), date(2024, 1, 3)


class FakeSessionState(dict):
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as error:
            raise AttributeError(key) from error

    def __setattr__(self, key, value):
        self[key] = value


class FakeContext:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


@pytest.fixture
def stub_page_ui(monkeypatch):
    import streamlit as st

    downloads = []

    def columns(specification, *args, **kwargs):
        count = (
            specification
            if isinstance(specification, int)
            else len(specification)
        )
        return [FakeContext() for _ in range(count)]

    def selectbox(label, options, *args, **kwargs):
        return options[0]

    monkeypatch.setattr(st, "columns", columns)
    monkeypatch.setattr(st, "expander", lambda *args, **kwargs: FakeContext())
    monkeypatch.setattr(st, "markdown", lambda *args, **kwargs: None)
    monkeypatch.setattr(st, "plotly_chart", lambda *args, **kwargs: None)
    monkeypatch.setattr(st, "dataframe", lambda *args, **kwargs: None)
    monkeypatch.setattr(st, "caption", lambda *args, **kwargs: None)
    monkeypatch.setattr(st, "selectbox", selectbox)
    monkeypatch.setattr(
        st,
        "download_button",
        lambda **kwargs: downloads.append(kwargs),
    )

    return downloads
