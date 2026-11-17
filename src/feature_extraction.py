
import numpy as np
import pandas as pd


# Raw BMS measurements required
CELL_VOLTAGE_COLUMNS = [
    f"U_Cell_{i}" for i in range(1, 9)
]

TEMPERATURE_COLUMNS = [
    f"Temperature_{i}" for i in range(1, 5)
]

BATTERY_VOLTAGE_COLUMN = "U_Battery"


# Features expected by the trained ML model
SELECTED_FEATURES = [
    "cell_voltage_spread",
    "U_Battery",
    "cell_voltage_std",
    "temperature_mean",
    "temperature_min",
    "temperature_max",
    "temperature_spread"
]


def extract_features(bms_data):
    """
    Convert raw BMS measurements into the seven
    features required by the VOLTRIX ML model.

    Parameters
    ----------
    bms_data : dict
        Raw cell voltages, temperatures and battery voltage.

    Returns
    -------
    dict
        Seven engineered ML features.
    """

    # Check required raw measurements
    required_columns = (
        CELL_VOLTAGE_COLUMNS
        + TEMPERATURE_COLUMNS
        + [BATTERY_VOLTAGE_COLUMN]
    )

    missing_columns = [
        column for column in required_columns
        if column not in bms_data
    ]

    if missing_columns:
        raise ValueError(
            f"Missing BMS measurements: {missing_columns}"
        )

    # Convert measurements to numerical values
    try:
        cell_voltages = np.array(
            [bms_data[col] for col in CELL_VOLTAGE_COLUMNS],
            dtype=float
        )

        temperatures = np.array(
            [bms_data[col] for col in TEMPERATURE_COLUMNS],
            dtype=float
        )

        battery_voltage = float(
            bms_data[BATTERY_VOLTAGE_COLUMN]
        )

    except (TypeError, ValueError) as error:
        raise ValueError(
            "BMS measurements must be numerical."
        ) from error

    # Reject missing or invalid measurements
    if not (
        np.isfinite(cell_voltages).all()
        and np.isfinite(temperatures).all()
        and np.isfinite(battery_voltage)
    ):
        raise ValueError(
            "BMS measurements contain missing or "
            "non-finite values."
        )

    # Cell-voltage feature engineering
    cell_voltage_mean = np.mean(cell_voltages)
    cell_voltage_min = np.min(cell_voltages)
    cell_voltage_max = np.max(cell_voltages)

    cell_voltage_spread = (
        cell_voltage_max - cell_voltage_min
    )

    # IMPORTANT: ddof=0 matches original training notebook
    cell_voltage_std = np.std(
        cell_voltages,
        ddof=0
    )

    # Temperature feature engineering
    temperature_mean = np.mean(temperatures)
    temperature_min = np.min(temperatures)
    temperature_max = np.max(temperatures)

    temperature_spread = (
        temperature_max - temperature_min
    )

    # Return features in the trained model's order
    features = {
        "cell_voltage_spread": float(cell_voltage_spread),
        "U_Battery": battery_voltage,
        "cell_voltage_std": float(cell_voltage_std),
        "temperature_mean": float(temperature_mean),
        "temperature_min": float(temperature_min),
        "temperature_max": float(temperature_max),
        "temperature_spread": float(temperature_spread)
    }

    return features
