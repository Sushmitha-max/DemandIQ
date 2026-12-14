import pandas as pd
import pytest

import src.models.predict as predictor


class ModelStub:
    def predict(self, feature_data):
        assert feature_data.columns.tolist() == ["feature_a", "feature_b"]
        return feature_data["feature_a"] + feature_data["feature_b"]


def test_prediction_accepts_mapping_and_preserves_input_columns(monkeypatch):
    monkeypatch.setattr(
        predictor,
        "load_model",
        lambda: (ModelStub(), ["feature_a", "feature_b"]),
    )
    input_data = {
        "feature_b": [4],
        "feature_a": [3],
        "metadata": ["keep"],
    }

    result = predictor.predict_sales(input_data)

    assert result.columns.tolist() == [
        "feature_b",
        "feature_a",
        "metadata",
        "predicted_sales",
    ]
    assert result["predicted_sales"].tolist() == [7]
    assert result["metadata"].tolist() == ["keep"]


def test_prediction_rejects_missing_model_features(monkeypatch):
    monkeypatch.setattr(
        predictor,
        "load_model",
        lambda: (ModelStub(), ["feature_a", "feature_b"]),
    )

    with pytest.raises(ValueError, match="Missing required features"):
        predictor.predict_sales(pd.DataFrame({"feature_a": [1]}))


def test_missing_model_artifact_has_explicit_error(tmp_path, monkeypatch):
    missing_model = tmp_path / "missing-model.joblib"
    monkeypatch.setattr(predictor, "MODEL_PATH", missing_model)

    with pytest.raises(FileNotFoundError, match="Trained model not found"):
        predictor.load_model()
