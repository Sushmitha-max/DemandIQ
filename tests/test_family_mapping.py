import pandas as pd
import pytest

import src.data.family_mapping as family_mapping
import src.data.mysql_connection as mysql_connection
import mysql.connector


class CursorStub:
    def __init__(self, rows=None, error=None):
        self.rows = rows or []
        self.error = error
        self.closed = False
        self.query = None

    def execute(self, query):
        self.query = query
        if self.error:
            raise self.error

    def fetchall(self):
        return self.rows

    def close(self):
        self.closed = True


class ConnectionStub:
    def __init__(self, cursor, connected=True):
        self._cursor = cursor
        self.connected = connected
        self.closed = False

    def cursor(self):
        return self._cursor

    def is_connected(self):
        return self.connected

    def close(self):
        self.closed = True


@pytest.fixture(autouse=True)
def clear_mapping_cache():
    family_mapping.load_family_mapping.clear()
    yield
    family_mapping.load_family_mapping.clear()


def test_successful_family_mapping_closes_cursor_and_connection(monkeypatch):
    cursor = CursorStub([(10, "Alpha"), (20, "Beta")])
    connection = ConnectionStub(cursor)
    monkeypatch.setattr(
        family_mapping,
        "create_connection",
        lambda: connection,
    )

    result = family_mapping.load_family_mapping()

    assert result.to_dict("records") == [
        {"product_family_id": 10, "family_name": "Alpha"},
        {"product_family_id": 20, "family_name": "Beta"},
    ]
    assert "FROM product_families" in cursor.query
    assert cursor.closed
    assert connection.closed


def test_missing_connection_returns_empty_mapping_and_warns(monkeypatch):
    warnings = []
    monkeypatch.setattr(family_mapping, "create_connection", lambda: None)
    monkeypatch.setattr(
        family_mapping.st,
        "warning",
        lambda message: warnings.append(message),
    )

    result = family_mapping.load_family_mapping()

    assert result.empty
    assert result.columns.tolist() == ["product_family_id", "family_name"]
    assert len(warnings) == 1
    assert "Using family IDs instead" in warnings[0]


def test_connection_error_from_invalid_credentials_returns_none(monkeypatch, capsys):
    def reject_connection(**kwargs):
        raise mysql.connector.Error("access denied")

    monkeypatch.setattr(
        mysql_connection.mysql.connector,
        "connect",
        reject_connection,
    )

    assert mysql_connection.create_connection() is None
    assert capsys.readouterr().out == ""


def test_query_error_returns_empty_mapping_and_releases_resources(monkeypatch):
    cursor = CursorStub(error=RuntimeError("query failed"))
    connection = ConnectionStub(cursor)
    warnings = []
    monkeypatch.setattr(
        family_mapping,
        "create_connection",
        lambda: connection,
    )
    monkeypatch.setattr(
        family_mapping.st,
        "warning",
        lambda message: warnings.append(message),
    )

    result = family_mapping.load_family_mapping()

    assert result.empty
    assert "Using family IDs instead" in warnings[0]
    assert "query failed" not in warnings[0]
    assert cursor.closed
    assert connection.closed


def test_missing_family_table_falls_back_and_closes_connection(monkeypatch):
    cursor = CursorStub(error=RuntimeError("product_families table missing"))
    connection = ConnectionStub(cursor)
    warnings = []
    monkeypatch.setattr(
        family_mapping,
        "create_connection",
        lambda: connection,
    )
    monkeypatch.setattr(
        family_mapping.st,
        "warning",
        lambda message: warnings.append(message),
    )

    result = family_mapping.load_family_mapping()

    assert result.empty
    assert "Using family IDs instead" in warnings[0]
    assert "product_families table missing" not in warnings[0]
    assert cursor.closed
    assert connection.closed


def test_disconnected_connection_is_still_closed(monkeypatch):
    cursor = CursorStub([(10, "Alpha")])
    connection = ConnectionStub(cursor, connected=False)
    monkeypatch.setattr(
        family_mapping,
        "create_connection",
        lambda: connection,
    )

    family_mapping.load_family_mapping()

    assert cursor.closed
    assert connection.closed


def test_family_names_fall_back_for_unmapped_ids():
    forecast = pd.DataFrame(
        {
            "product_family_id": [10, 20],
            "predicted_sales": [1.0, 2.0],
        }
    )
    mapping = pd.DataFrame(
        {
            "product_family_id": [10],
            "family_name": ["Alpha"],
        }
    )

    result = family_mapping.merge_family_names(forecast, mapping)

    assert len(result) == len(forecast)
    assert result["family_name"].tolist() == ["Alpha", "Family 20"]


def test_empty_mapping_uses_id_fallback_without_losing_records():
    forecast = pd.DataFrame({"product_family_id": [10, 20]})
    mapping = pd.DataFrame(
        columns=["product_family_id", "family_name"]
    )

    result = family_mapping.merge_family_names(forecast, mapping)

    assert result["family_name"].tolist() == ["Family 10", "Family 20"]
    assert len(result) == 2
