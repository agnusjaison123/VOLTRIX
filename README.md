# VOLTRIX

## Module 1 - Cell Level Voltage Spread Prediction

VOLTRIX is an agentic AI framework for effective fast charging in electric vehicle batteries. This repository currently contains **Module 1**, the machine-learning module for predicting future cell-level voltage spread. Integration with the Digital Twin and Agentic AI modules is pending.

**Project status:** Module 1 completed; downstream module integration remains pending.

## Module 1 overview

Module 1 uses battery management system (BMS) measurements to estimate cell-voltage spread approximately five minutes ahead. Cell-voltage spread is the maximum cell voltage minus the minimum cell voltage. It is an imbalance indicator; this model does not predict state of health (SOH), remaining capacity, or battery lifetime.

The development workflow covers dataset inspection and cleaning, feature engineering, target preparation, feature selection, model comparison, and an inference pipeline with standardized output.

## Dataset and preparation

The current experiments use **System 28**.

| Measure | Result |
|---|---:|
| Original observations | 266,067 |
| Exact duplicate rows removed | 137 |
| Clean observations | 265,930 |
| Missing values after cleaning | 0 |
| Date range | 2014-08-21 to 2015-02-26 |
| Mean sampling interval | 61.44 seconds |

Sampling is irregular. The five-minute target is matched to a future observation 300–330 seconds later (mean: approximately 301.96 seconds).

The tracked raw data includes Systems 25, 26, and 28. Raw CSV files larger than GitHub's 100 MB per-file limit are excluded; download those files separately if you need them for experiments. System 28 is the dataset used for the current Module 1 results. Dataset information and licensing are in [`reports/data_dictionary.md`](reports/data_dictionary.md) and [`licenses/license.txt`](licenses/license.txt).

## Features

The selected model uses these seven features:

| Feature | Definition |
|---|---|
| `cell_voltage_spread` | Maximum minus minimum of the eight cell voltages |
| `U_Battery` | Battery-pack voltage |
| `cell_voltage_std` | Population standard deviation of the eight cell voltages (`ddof=0`) |
| `temperature_mean` | Mean of four temperature measurements |
| `temperature_min` | Minimum of four temperature measurements |
| `temperature_max` | Maximum of four temperature measurements |
| `temperature_spread` | Maximum minus minimum of four temperature measurements |

## Model and evaluation

Ridge Regression, Decision Tree, Random Forest, Gradient Boosting, and XGBoost were evaluated with chronological data splits. The saved five-minute candidate is a `HistGradientBoostingRegressor` trained with the seven selected features.

| Holdout method | MAE (V) | RMSE (V) |
|---|---:|---:|
| HistGradientBoostingRegressor | 0.000662 | 0.000893 |
| Persistence baseline | 0.000472 | 0.000797 |

The persistence baseline currently performs better than the ML candidate on holdout data. The saved model is therefore experimental, not a production-ready improvement over persistence. Detailed parameters and metrics are in [`models/voltrix_gradient_boosting_5min_metadata.json`](models/voltrix_gradient_boosting_5min_metadata.json).

## Run the inference pipeline

Install the runtime packages:

```bash
pip install numpy pandas scikit-learn joblib
```

Then pass the eight cell voltages, four temperature readings, and pack voltage to the pipeline:

```python
from src.voltrix_ml_pipeline import VoltrixMLPipeline

bms_measurements = {
    "U_Battery": 350.0,
    **{f"U_Cell_{i}": 3.7 for i in range(1, 9)},
    **{f"Temperature_{i}": 25.0 for i in range(1, 5)},
}

pipeline = VoltrixMLPipeline(prediction_mode="compare")
result = pipeline.process(bms_measurements)
print(result["formatted_output"])
```

Supported modes are `gradient_boosting`, `persistence`, and `compare`. The comparison mode returns both predictions in the standardized output.

## Repository layout

- `src/` — feature extraction, prediction, pipeline validation, and output formatting.
- `notebooks/` — dataset inspection, cleaning, feature engineering, target preparation, feature selection, and horizon analysis.
- `models/` — serialized model artifacts and metadata.
- `data/raw/`, `data/interim/`, `data/processed/` — source and derived datasets; oversized raw CSVs are not tracked.
- `reports/` — Module 1 documentation, data dictionary, dataset metadata, and cleaning report.
- `licenses/` — dataset/library license information.

For the full development record, see [`reports/ML_module_documentation.md`](reports/ML_module_documentation.md).
