# VOLTRIX – Module 1: Machine Learning

**Module:** Machine Learning (M1)  
**Project:** VOLTRIX – Intelligent EV Battery Monitoring and Adaptive Fast-Charging Framework  
**Status:** Initial ML pipeline implementation completed; downstream integration pending  
**Prediction Horizon:** 5 Minutes

---

## 1. Introduction

The Machine Learning module of VOLTRIX is responsible for analysing Battery Management System (BMS) measurements and predicting future cell-voltage spread.

The module uses historical battery measurements to develop a predictive model that estimates changes in cell-voltage imbalance over a five-minute horizon.

The ML module provides predictive information to other VOLTRIX components, particularly the Digital Twin and Agentic AI modules. These predictions can support battery-condition assessment and subsequent charging-related decisions.

The current implementation focuses on cell-voltage spread prediction and does not directly estimate State of Health (SOH), remaining capacity or battery lifetime.

## 2. Objectives

The primary objectives of M1 are:

1. Inspect and preprocess historical battery datasets.
2. Perform feature engineering using available BMS measurements.
3. Prepare a future cell-voltage-spread prediction target.
4. Identify relevant features through feature selection.
5. Develop and compare different regression algorithms.
6. Optimise the selected prediction model.
7. Evaluate prediction performance against a persistence baseline.
8. Develop a reusable inference pipeline.
9. Standardise ML outputs for integration with other VOLTRIX modules.

## 3. Dataset Description

The initial ML development uses System 28 from the selected battery dataset.

### 3.1 Dataset inspection

| Parameter | Value |
|---|---:|
| Original observations | 266,067 |
| Observations after cleaning | 265,930 |
| Processed columns | 36 |
| Duplicate rows removed | 137 |
| Missing values after cleaning | 0 |
| First timestamp | 2014-08-21 |
| Last timestamp | 2015-02-26 |

### 3.2 Sampling characteristics

The dataset contains irregular sampling intervals.

| Parameter | Sampling interval |
|---|---:|
| Mean | 61.44 seconds |
| Median | 60 seconds |
| Minimum | 0 seconds |
| Maximum | 624,790 seconds |

The most common intervals are 60 seconds and 61 seconds.

Repeated timestamps and distinct measurements sharing timestamps were examined during preprocessing. Exact duplicate records were removed without discarding distinct measurements solely because they shared a timestamp.

## 4. Data Preprocessing

The preprocessing stage consisted of:

- Dataset inspection.
- Duplicate identification.
- Exact duplicate removal.
- Missing-value verification.
- Timestamp inspection.
- Sampling interval analysis.
- Processed dataset preparation.

After removing 137 exact duplicate rows, the cleaned dataset contained 265,930 observations with no missing values.

## 5. Feature Engineering

Feature engineering was performed using cell-voltage measurements, battery voltage and temperature measurements.

### 5.1 Engineered features

The initial feature engineering stage generated ten additional features.

The selected model subsequently uses seven features.

| Feature | Description |
|---|---|
| cell_voltage_spread | Maximum cell voltage minus minimum cell voltage |
| U_Battery | Recorded battery voltage |
| cell_voltage_std | Population standard deviation of cell voltages |
| temperature_mean | Average of four temperature measurements |
| temperature_min | Minimum temperature measurement |
| temperature_max | Maximum temperature measurement |
| temperature_spread | Maximum temperature minus minimum temperature |

Cell-voltage standard deviation uses `ddof=0`, matching the original feature engineering implementation.

### 5.2 Selected features

Feature correlation analysis, Random Forest importance and permutation importance were used to investigate feature relevance.

The final reduced feature set contains:

1. cell_voltage_spread
2. U_Battery
3. cell_voltage_std
4. temperature_mean
5. temperature_min
6. temperature_max
7. temperature_spread

The feature selection experiments reduced the candidate feature count from 13 to 7.

## 6. Target Preparation

The prediction target is future cell-voltage spread.

The five-minute prediction horizon was selected after comparing 1-minute, 5-minute and 10-minute horizons.

### 6.1 Target definition

The target represents cell-voltage spread approximately five minutes after the current observation.

The prediction is therefore a future imbalance proxy rather than a direct SOH or capacity prediction.

### 6.2 Horizon comparison

| Horizon | Valid targets | Invalid targets | Availability |
|---|---:|---:|---:|
| 1 minute | 263,445 | 2,485 | 99.07% |
| 5 minutes | 263,189 | 2,741 | 98.97% |
| 10 minutes | 262,971 | 2,959 | 98.89% |

The five-minute horizon was retained as the experimental prediction horizon.

For this horizon, the actual sampling delays of matched observations were between 300 and 330 seconds, with a mean delay of approximately 301.96 seconds.

## 7. Model Development

Multiple regression algorithms were evaluated using chronological training, validation and test splits.

### 7.1 Algorithms evaluated

- Ridge Regression
- Decision Tree Regressor
- Random Forest Regressor
- Gradient Boosting
- XGBoost

### 7.2 Feature-set comparison

The initial experiments compared all 13 candidate features against the reduced seven-feature set.

The reduced feature set produced better validation performance for the original Gradient