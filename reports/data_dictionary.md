@"
# VOLTRIX Module 1 Data Dictionary
## Source file
- Example file: data_sys_28.csv
- System identifier: extracted from the filename
- Sampling interval in sample: approximately 5 seconds
- Delimiter: comma

## Columns

| Column | Meaning | Role |
|---|---|---|
| Timestamp | Measurement timestamp | Time index |
| U_Battery | Battery-pack voltage | Input feature |
| I_Battery | Battery-pack current | Input feature |
| SOC_Battery | Battery state of charge | Input feature and safety constraint |
| Temperature_1 | Temperature sensor 1 | Thermal feature |
| Temperature_2 | Temperature sensor 2 | Thermal feature |
| Temperature_3 | Temperature sensor 3 | Thermal feature |
| Temperature_4 | Temperature sensor 4 | Thermal feature |
| U_CR | Charger/control-unit voltage; exact meaning to verify | Charging feature |
| I_CR | Charger/control-unit current; exact meaning to verify | Charging feature |
| U_Cell_1 to U_Cell_8 | Individual cell voltages | Cell-level input features |
| I_CNV_Cell_1 to I_CNV_Cell_8 | Cell converter-current signals; exact balancing interpretation to verify | Cell-level input features |

## Derived features

The following features will be calculated later:

- Minimum cell voltage
- Maximum cell voltage
- Cell-voltage spread
- Cell-voltage deviation from pack median
- Maximum temperature
- Temperature spread
- Charging/discharging state
- C-rate
- Converter-current magnitude
- Persistent cell-imbalance duration
- Weak-cell-risk score

## Target definition

Direct SOH, capacity, and RUL labels are not visible in the inspected header. The initial TUM-based target is therefore:

- Persistent cell-voltage imbalance
- Weak-cell risk
- Bottleneck-cell risk

These are proxy targets and must not be reported as direct capacity-based SOH.

## Temperature interpretation

The four temperature signals must be interpreted according to the dataset documentation. If the sensors are shared between adjacent cells, they will be represented as regional temperatures rather than exact individual-cell temperatures.

## Notes

- The system ID will be added from the CSV filename.
- The raw CSV files will not be modified.
- The meaning of U_CR, I_CR, and I_CNV_Cell signals must be confirmed from the dataset documentation.
"@ | Set-Content .\reports\data_dictionary.md -Encoding UTF8
