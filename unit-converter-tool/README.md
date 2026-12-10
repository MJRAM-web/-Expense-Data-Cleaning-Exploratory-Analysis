# Unit Converter Tool – CODTECH Python Programming Internship

## Project overview
A command-line Python application that converts values across six categories: length, mass, temperature, speed, volume and time. It supports single conversions, listing supported units, and batch CSV conversions.

## Features
- Six conversion categories with common metric and customary units.
- Temperature conversion between Celsius, Fahrenheit and Kelvin.
- Single-value command-line conversion.
- Batch CSV conversion with per-row error handling.
- Clear validation for unsupported units, invalid numbers and values below absolute zero.
- No third-party dependencies; uses the Python standard library.

## Folder structure
- `converter.py` — conversion functions and command-line interface.
- `requirements.txt` — documents standard-library-only dependencies.
- `sample_data/conversions.csv` — sample batch input with normal and boundary values.
- `outputs/batch_results.csv` — generated batch conversion output.
- `outputs/demo_run.txt` — sample command outputs.
- `outputs/validation_summary.txt` — test and demonstration summary.
- `tests/test_converter.py` — automated normal and boundary tests.
- `tests/test_results.txt` — recorded test results.

## Requirements
Python 3.9 or newer. No third-party packages are required.

## Single conversion
```bash
python converter.py --category length --value 5 --from-unit km --to-unit m
```
Expected: `5 km = 5000 m`

## List supported units
```bash
python converter.py --category temperature --list-units
python converter.py --category mass --list-units
```

## Batch conversion
```bash
python converter.py --input-csv sample_data/conversions.csv --output-csv outputs/batch_results.csv
```
The input CSV must contain `value`, `category`, `from_unit` and `to_unit` columns. Results contain additional `result`, `status` and `error` columns.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Conversion approach
Length, mass, speed, volume and time are converted through a canonical base unit using conversion factors. Temperature uses dedicated formulas:
- Celsius to Fahrenheit: `(C × 9/5) + 32`
- Fahrenheit to Celsius: `(F − 32) × 5/9`
- Celsius to Kelvin: `C + 273.15`

## Observations
- 5 km converts to 5,000 m.
- 2,500 g converts to 2.5 kg.
- 100 °C converts to 212 °F.
- −40 °C equals −40 °F.
- Temperatures below absolute zero are rejected.
- Batch mode reports invalid rows without stopping other conversions.

## Limitations
The tool supports a defined list of common units, not every scientific unit. Volume uses US customary gallon and cup definitions. Floating-point results may contain tiny rounding differences.
