from pathlib import Path
import joblib
import numpy as np
import pandas as pd


# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Define saved model path
MODEL_PATH = PROJECT_ROOT / "models" / "random_forest_model.joblib"


def load_model():
    """Load the trained Random Forest model and feature names."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    model_artifact = joblib.load(MODEL_PATH)

    if not isinstance(model_artifact, dict):
        raise ValueError(
            "Trained model artifact must be a dictionary."
        )

    if "model" not in model_artifact or "features" not in model_artifact:
        raise ValueError(
            "Trained model artifact must contain 'model' and 'features'."
        )

    model = model_artifact["model"]
    features = list(model_artifact["features"])

    if len(features) != len(set(features)):
        raise ValueError(
            "Trained model feature names must be unique."
        )

    model_feature_count = getattr(model, "n_features_in_", None)
    if (
        model_feature_count is not None
        and model_feature_count != len(features)
    ):
        raise ValueError(
            "Trained model feature count does not match stored feature names."
        )

    model_feature_names = getattr(model, "feature_names_in_", None)
    if (
        model_feature_names is not None
        and list(model_feature_names) != features
    ):
        raise ValueError(
            "Trained model feature order does not match stored feature names."
        )

    return model, features


def predict_sales(input_data):
    """Generate sales predictions using the saved Random Forest model."""

    model, features = load_model()

    input_df = pd.DataFrame(input_data)

    missing_features = [
        feature for feature in features
        if feature not in input_df.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing required features: {missing_features}"
        )

    features_input = input_df[features].copy()
    predictions = np.asarray(model.predict(features_input))

    if predictions.ndim != 1 or len(predictions) != len(input_df):
        raise ValueError(
            "Model predictions must contain one value per input record."
        )

    if not np.isfinite(predictions).all():
        raise ValueError(
            "Model predictions must contain only finite values."
        )

    result = input_df.copy()
    result["predicted_sales"] = predictions
    return result