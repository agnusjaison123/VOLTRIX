
import joblib
import numpy as np
import pandas as pd

from pathlib import Path


# Locate VOLTRIX project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "voltrix_gradient_boosting_5min.pkl"
)


# Features required by the trained model
SELECTED_FEATURES = [
    "cell_voltage_spread",
    "U_Battery",
    "cell_voltage_std",
    "temperature_mean",
    "temperature_min",
    "temperature_max",
    "temperature_spread"
]


class VoltageSpreadPredictor:

    def __init__(self):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model not found: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

    def predict(self, battery_data):

        # Check required features
        missing_features = [
            feature
            for feature in SELECTED_FEATURES
            if feature not in battery_data
        ]

        if missing_features:
            raise ValueError(
                f"Missing features: {missing_features}"
            )

        # Prepare input
        input_data = pd.DataFrame(
            [{
                feature: battery_data[feature]
                for feature in SELECTED_FEATURES
            }]
        )

        # Validate numerical values
        input_data = input_data.astype(float)

        if not np.isfinite(input_data.to_numpy()).all():
            raise ValueError(
                "Input contains invalid numerical values."
            )

        # Predict future voltage spread
        predicted_spread = float(
            self.model.predict(input_data)[0]
        )

        current_spread = float(
            battery_data["cell_voltage_spread"]
        )

        predicted_change = (
            predicted_spread - current_spread
        )

        # Persistence reference
        persistence_prediction = current_spread

        return {
            "current_voltage_spread": current_spread,
            "predicted_voltage_spread_5min": predicted_spread,
            "predicted_change": predicted_change,
            "persistence_prediction": persistence_prediction,
            "prediction_horizon_minutes": 5
        }
