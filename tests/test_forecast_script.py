import hashlib
import importlib
import os
import sys
from pathlib import Path
import subprocess
from unittest.mock import Mock

import joblib
import pandas as pd
import pytest


MODULE_NAME = "src.models.forecast_test"


@pytest.fixture
def imported_forecast_module(monkeypatch, tmp_path):
    module_path = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "models"
        / "forecast_test.py"
    )
    sandbox_module_path = (
        tmp_path / "sandbox" / "src" / "models" / "forecast_test.py"
    )
    forecast_file = (
        tmp_path / "sandbox" / "data" / "processed" / "test_forecasts.csv"
    )
    forecast_file.parent.mkdir(parents=True)
    original_bytes = b"sales_date,predicted_sales\n2024-01-01,12.5\n"
    forecast_file.write_bytes(original_bytes)
    original_hash = hashlib.sha256(original_bytes).hexdigest()

    original_resolve = Path.resolve
    module_path_key = os.path.normcase(os.path.abspath(str(module_path)))

    def resolve_in_sandbox(path, *args, **kwargs):
        path_key = os.path.normcase(os.path.abspath(str(path)))
        if path_key == module_path_key:
            return sandbox_module_path
        return original_resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", resolve_in_sandbox)

    blocked = Mock(side_effect=AssertionError("Import performed file I/O"))
    monkeypatch.setattr(pd, "read_csv", blocked)
    monkeypatch.setattr(joblib, "load", blocked)
    monkeypatch.setattr(pd.DataFrame, "to_csv", blocked)

    previous_module = sys.modules.pop(MODULE_NAME, None)
    try:
        module = importlib.import_module(MODULE_NAME)
        blocked.assert_not_called()
        yield module, forecast_file, original_hash
    finally:
        sys.modules.pop(MODULE_NAME, None)
        if previous_module is not None:
            sys.modules[MODULE_NAME] = previous_module


def test_import_does_not_generate_forecasts(imported_forecast_module):
    module, _, _ = imported_forecast_module
    assert callable(module.main)


def test_import_does_not_modify_existing_forecast_csv(
    imported_forecast_module,
):
    module, forecast_file, original_hash = imported_forecast_module
    assert module.OUTPUT_FILE == forecast_file
    assert hashlib.sha256(forecast_file.read_bytes()).hexdigest() == original_hash


def test_pytest_discovery_excludes_forecast_generator():
    project_root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
        ],
        cwd=project_root,
        check=True,
        capture_output=True,
        text=True,
    )
    node_ids = [
        line.strip()
        for line in result.stdout.splitlines()
        if "::" in line
    ]

    assert node_ids
    assert all(node_id.startswith("tests/") for node_id in node_ids)
    assert not any("forecast_test.py" in node_id for node_id in node_ids)
