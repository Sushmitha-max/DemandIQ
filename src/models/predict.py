from pathlib import Path
import joblib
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

    model = model_artifact["model"]
    features = model_artifact["features"]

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
    predictions = model.predict(features_input)

    result = input_df.copy()
    result["predicted_sales"] = predictions
    return result