
"""
VOLTRIX ML Output Formatter

Standardizes prediction results for downstream modules.
"""

from datetime import datetime, timezone


class MLOutputFormatter:

    @staticmethod
    def format_output(pipeline_result):

        if pipeline_result.get("status") != "success":
            raise ValueError("Cannot format an unsuccessful pipeline result.")

        mode = pipeline_result["prediction_mode"]
        features = pipeline_result["features"]
        prediction = pipeline_result["prediction"]

        def format_prediction(data, method):

            return {
                "prediction_method": method,
                "current_voltage_spread": float(
                    data["current_voltage_spread"]
                ),
                "predicted_voltage_spread_5min": float(
                    data["predicted_voltage_spread_5min"]
                ),
                "predicted_change": float(
                    data["predicted_change"]
                ),
                "prediction_horizon_minutes": int(
                    data["prediction_horizon_minutes"]
                )
            }

        output = {
            "module": "VOLTRIX_ML",
            "status": "success",
            "prediction_mode": mode,
            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "features": {
                key: float(value)
                for key, value in features.items()
            }
        }

        if mode == "compare":

            output["predictions"] = {
                "gradient_boosting": format_prediction(
                    prediction["gradient_boosting"],
                    "Gradient Boosting"
                ),
                "persistence": format_prediction(
                    prediction["persistence"],
                    "Persistence"
                )
            }

        else:

            output["prediction"] = format_prediction(
                prediction,
                prediction["method"]
            )

        return output
