import pandas as pd
import pytest

import src.models.predict as predictor


class ModelStub:
    n_features_in_ = 2
    feature_names_in_ = ["feature_a", "feature_b"]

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


def test_real_model_artifact_has_expected_feature_order():
    model, features = predictor.load_model()

    assert len(features) == 18
    assert list(model.feature_names_in_) == features
    assert model.n_features_in_ == len(features)


def test_prediction_output_is_one_finite_value_per_record(monkeypatch):
    class FiniteModelStub:
        def predict(self, feature_data):
            return feature_data["feature_a"] + feature_data["feature_b"]

        def fit(self, *args, **kwargs):
            raise AssertionError("Prediction must not retrain the model")

    monkeypatch.setattr(
        predictor,
        "load_model",
        lambda: (FiniteModelStub(), ["feature_a", "feature_b"]),
    )
    result = predictor.predict_sales(
        {
            "feature_a": [1.0, 3.0],
            "feature_b": [2.0, 4.0],
        }
    )

    assert result["predicted_sales"].tolist() == [3.0, 7.0]
    assert len(result["predicted_sales"]) == 2
    assert result["predicted_sales"].map(pd.notna).all()


def test_model_artifact_feature_count_mismatch_is_rejected(
    tmp_path,
    monkeypatch,
):
    model_path = tmp_path / "incompatible-model.joblib"
    model_path.touch()
    monkeypatch.setattr(predictor, "MODEL_PATH", model_path)
    monkeypatch.setattr(
        predictor.joblib,
        "load",
        lambda path: {
            "model": type(
                "MismatchedModel",
                (),
                {"n_features_in_": 2},
            )(),
            "features": ["feature_a"],
        },
    )

    with pytest.raises(ValueError, match="feature count"):
        predictor.load_model()


def test_model_artifact_feature_order_mismatch_is_rejected(
    tmp_path,
    monkeypatch,
):
    model_path = tmp_path / "incompatible-model.joblib"
    model_path.touch()
    monkeypatch.setattr(predictor, "MODEL_PATH", model_path)
    monkeypatch.setattr(
        predictor.joblib,
        "load",
        lambda path: {
            "model": type(
                "MismatchedModel",
                (),
                {
                    "n_features_in_": 2,
                    "feature_names_in_": [
                        "feature_b",
                        "feature_a",
                    ],
                },
            )(),
            "features": ["feature_a", "feature_b"],
        },
    )

    with pytest.raises(ValueError, match="feature order"):
        predictor.load_model()


@pytest.mark.parametrize(
    "predictions",
    [
        [float("inf")],
        [float("nan")],
        [[1.0]],
        [1.0, 2.0],
    ],
)
def test_invalid_prediction_output_is_rejected(monkeypatch, predictions):
    class InvalidModelStub:
        def predict(self, feature_data):
            return predictions

    monkeypatch.setattr(
        predictor,
        "load_model",
        lambda: (InvalidModelStub(), ["feature_a", "feature_b"]),
    )

    with pytest.raises(ValueError, match="predictions"):
        predictor.predict_sales(
            {"feature_a": [1.0], "feature_b": [2.0]}
        )
