import pandas as pd
from pathlib import Path

file_path = Path("data/raw/field_data/data_sys_28.csv")

sample = pd.read_csv(
    file_path,
    nrows=1000,
    parse_dates=["Timestamp"]
)

sample["system_id"] = 28

print("Shape:", sample.shape)
print("\nColumns:")
print(sample.columns.tolist())

print("\nData types:")
print(sample.dtypes)

print("\nMissing values:")
print(sample.isna().sum())

print("\nTime range:")
print(sample["Timestamp"].min(), "to", sample["Timestamp"].max())

print("\nFirst five rows:")
print(sample.head())
