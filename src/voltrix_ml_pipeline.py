
"""
=========================================================
VOLTRIX - MACHINE LEARNING PIPELINE
=========================================================

Responsibilities:
1. Validate raw BMS measurements
2. Extract engineered ML features
3. Generate voltage spread predictions
4. Support configurable prediction strategies
5. Validate prediction results
6. Generate standardized ML output
7. Provide an interface for downstream VOLTRIX modules

Prediction Modes:
- gradient_boosting
- persistence
- compare
=========================================================
"""

import numpy as np


# =========================================================
# 1. MODULE IMPORTS
# =========================================================

try:
    # Package imports
    from .feature_extraction import (
        extract_features,
        CELL_VOLTAGE_COLUMNS,
        TEMPERATURE_COLUMNS,
        SELECTED_FEATURES
    )

    from .predict_voltage_spread import VoltageSpreadPredictor

    from .ml_output_formatter import MLOutputFormatter


except ImportError:
    # Direct imports when src is added to sys.path
    from feature_extraction import (
        extract_features,
        CELL_VOLTAGE_COLUMNS,
        TEMPERATURE_COLUMNS,
        SELECTED_FEATURES
    )

    from predict_voltage_spread import VoltageSpreadPredictor

    from ml_output_formatter import MLOutputFormatter


# =========================================================
# 2. MAIN PIPELINE CLASS
# =========================================================

class VoltrixMLPipeline:

    VALID_MODES = [
        "gradient_boosting",
        "persistence",
        "compare"
    ]

    def __init__(self, prediction_mode="gradient_boosting"):

        # Validate prediction mode
        if prediction_mode not in self.VALID_MODES:
            raise ValueError(
                f"Invalid prediction mode: {prediction_mode}. "
                f"Choose from {self.VALID_MODES}"
            )

        self.prediction_mode = prediction_mode

        # Initialize ML model only when required
        if prediction_mode in [
            "gradient_boosting",
            "compare"
        ]:
            self.predictor = VoltageSpreadPredictor()

        else:
            self.predictor = None

        # Required raw BMS measurements
        self.required_inputs = (
            CELL_VOLTAGE_COLUMNS
            + TEMPERATURE_COLUMNS
            + ["U_Battery"]
        )

        print(
            "VOLTRIX ML Pipeline initialized successfully."
        )

        print(
            f"Prediction Mode: {self.prediction_mode}"
        )


    # =====================================================
    # 3. RAW BMS INPUT VALIDATION
    # =====================================================

    def validate_input(self, bms_data):

        # Check input structure
        if not isinstance(bms_data, dict):
            raise TypeError(
                "BMS input must be a dictionary."
            )

        # Check missing measurements
        missing = [
            key for key in self.required_inputs
            if key not in bms_data
        ]

        if missing:
            raise ValueError(
                f"Missing BMS measurements: {missing}"
            )

        # Validate numerical measurements
        for key in self.required_inputs:

            value = bms_data[key]

            # Reject boolean values
            if isinstance(value, (bool, np.bool_)):
                raise ValueError(
                    f"Invalid boolean measurement: {key}"
                )

            # Check numerical conversion
            try:
                numeric_value = float(value)

            except (TypeError, ValueError):
                raise ValueError(
                    f"Non-numerical measurement: {key}"
                )

            # Reject NaN and infinite values
            if not np.isfinite(numeric_value):
                raise ValueError(
                    f"Invalid numerical value in: {key}"
                )

        return True


    # =====================================================
    # 4. PERSISTENCE PREDICTION
    # =====================================================

    def generate_persistence_prediction(self, current_spread):

        """
        Persistence baseline:

        Assumes future voltage spread remains equal
        to the current observed voltage spread.
        """

        return {
            "method": "Persistence",

            "current_voltage_spread": current_spread,

            "predicted_voltage_spread_5min": current_spread,

            "predicted_change": 0.0,

            "persistence_prediction": current_spread,

            "prediction_horizon_minutes": 5
        }


    # =====================================================
    # 5. PREDICTION VALIDATION
    # =====================================================

    def validate_prediction(self, prediction):

        required_fields = [
            "current_voltage_spread",
            "predicted_voltage_spread_5min",
            "predicted_change",
            "prediction_horizon_minutes"
        ]

        # Check required prediction fields
        missing = [
            key for key in required_fields
            if key not in prediction
        ]

        if missing:
            raise ValueError(
                f"Missing prediction fields: {missing}"
            )

        # Check prediction values
        for key in required_fields:

            value = prediction[key]

            if isinstance(value, (bool, np.bool_)):
                raise ValueError(
                    f"Invalid prediction value: {key}"
                )

            try:
                numeric_value = float(value)

            except (TypeError, ValueError):
                raise ValueError(
                    f"Non-numerical prediction: {key}"
                )

            if not np.isfinite(numeric_value):
                raise ValueError(
                    f"Invalid prediction result: {key}"
                )

        return True


    # =====================================================
    # 6. MAIN PROCESSING FUNCTION
    # =====================================================

    def process(self, bms_data):

        """
        Complete VOLTRIX ML processing pipeline.

        Input:
            Raw BMS measurements

        Output:
            Engineered features
            ML predictions
            Standardized output
        """

        # -------------------------------------------------
        # STEP 1: Validate raw BMS input
        # -------------------------------------------------

        self.validate_input(bms_data)


        # -------------------------------------------------
        # STEP 2: Extract engineered features
        # -------------------------------------------------

        features = extract_features(bms_data)


        # -------------------------------------------------
        # STEP 3: Validate extracted features
        # -------------------------------------------------

        if set(features.keys()) != set(SELECTED_FEATURES):

            raise ValueError(
                "Extracted features do not match "
                "the trained model requirements."
            )

        feature_values = np.array(
            [
                features[key]
                for key in SELECTED_FEATURES
            ],
            dtype=float
        )

        if not np.isfinite(feature_values).all():

            raise ValueError(
                "Extracted features contain invalid values."
            )

        current_spread = float(
            features["cell_voltage_spread"]
        )


        # -------------------------------------------------
        # STEP 4: Generate predictions
        # -------------------------------------------------

        comparison = {}


        # Gradient Boosting prediction
        if self.prediction_mode in [
            "gradient_boosting",
            "compare"
        ]:

            gb_prediction = self.predictor.predict(
                features
            )

            self.validate_prediction(
                gb_prediction
            )

            gb_prediction["method"] = "Gradient Boosting"

            comparison["gradient_boosting"] = (
                gb_prediction
            )


        # Persistence prediction
        if self.prediction_mode in [
            "persistence",
            "compare"
        ]:

            persistence_prediction = (
                self.generate_persistence_prediction(
                    current_spread
                )
            )

            self.validate_prediction(
                persistence_prediction
            )

            comparison["persistence"] = (
                persistence_prediction
            )


        # -------------------------------------------------
        # STEP 5: Select prediction output
        # -------------------------------------------------

        if self.prediction_mode == "gradient_boosting":

            prediction = comparison["gradient_boosting"]


        elif self.prediction_mode == "persistence":

            prediction = comparison["persistence"]


        else:

            prediction = {
                "method": "Comparison",

                "gradient_boosting": (
                    comparison["gradient_boosting"]
                ),

                "persistence": (
                    comparison["persistence"]
                )
            }


        # -------------------------------------------------
        # STEP 6: Prepare original pipeline result
        # -------------------------------------------------

        result = {

            "status": "success",

            "module": "VOLTRIX_ML",

            "prediction_mode": self.prediction_mode,

            "features": features,

            "prediction": prediction,

            "comparison": comparison
        }


        # -------------------------------------------------
        # STEP 7: Generate standardized ML output
        # -------------------------------------------------

        formatted_output = (
            MLOutputFormatter.format_output(
                result
            )
        )

        result["formatted_output"] = (
            formatted_output
        )


        # -------------------------------------------------
        # STEP 8: Return complete pipeline result
        # -------------------------------------------------

        return result


# =========================================================
# 7. END OF VOLTRIX ML PIPELINE
# =========================================================
