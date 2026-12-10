import argparse
import csv
import math
from pathlib import Path

FACTORS = {
    "length": {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001, "mi": 1609.344, "ft": 0.3048, "in": 0.0254, "yd": 0.9144},
    "mass": {"kg": 1.0, "g": 0.001, "mg": 0.000001, "lb": 0.45359237, "oz": 0.028349523125, "t": 1000.0},
    "speed": {"m/s": 1.0, "km/h": 1.0 / 3.6, "mph": 0.44704, "ft/s": 0.3048, "knot": 0.5144444444444445},
    "volume": {"L": 1.0, "mL": 0.001, "m3": 1000.0, "gal": 3.785411784, "qt": 0.946352946, "cup": 0.2365882365},
    "time": {"s": 1.0, "min": 60.0, "h": 3600.0, "day": 86400.0, "week": 604800.0},
}
ALIASES = {
    "length": {"meter":"m","meters":"m","kilometer":"km","kilometers":"km","centimeter":"cm","centimeters":"cm","millimeter":"mm","millimeters":"mm","mile":"mi","miles":"mi","foot":"ft","feet":"ft","inch":"in","inches":"in","yard":"yd","yards":"yd"},
    "mass": {"kilogram":"kg","kilograms":"kg","gram":"g","grams":"g","milligram":"mg","milligrams":"mg","pound":"lb","pounds":"lb","lbs":"lb","ounce":"oz","ounces":"oz","tonne":"t","tonnes":"t"},
    "speed": {"kph":"km/h","mps":"m/s","knots":"knot","kt":"knot"},
    "volume": {"liter":"L","liters":"L","litre":"L","litres":"L","milliliter":"mL","milliliters":"mL","gallon":"gal","gallons":"gal","quart":"qt","quarts":"qt","cups":"cup"},
    "time": {"sec":"s","second":"s","seconds":"s","minute":"min","minutes":"min","hr":"h","hour":"h","hours":"h","days":"day","weeks":"week"},
}
TEMPERATURE_ALIASES = {"c":"C","celsius":"C","°c":"C","f":"F","fahrenheit":"F","°f":"F","k":"K","kelvin":"K"}


def normalize_unit(category, unit):
    value = str(unit).strip()
    lower = value.lower().replace(" ", "")
    if category == "temperature":
        if lower not in TEMPERATURE_ALIASES:
            raise ValueError(f"Unsupported temperature unit: {unit}")
        return TEMPERATURE_ALIASES[lower]
    aliases = ALIASES.get(category, {})
    if lower in aliases:
        return aliases[lower]
    if category == "volume" and value in FACTORS[category]:
        return value
    return lower


def convert(value, category, from_unit, to_unit):
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Value must be a valid number.") from exc
    if not math.isfinite(number):
        raise ValueError("Value must be finite; NaN and infinity are not supported.")

    category = str(category).strip().lower()
    if category == "temperature":
        source = normalize_unit(category, from_unit)
        target = normalize_unit(category, to_unit)
        if source == "C":
            celsius = number
        elif source == "F":
            celsius = (number - 32.0) * 5.0 / 9.0
        else:
            celsius = number - 273.15
        if celsius < -273.15 - 1e-10:
            raise ValueError("Temperature cannot be below absolute zero (-273.15 C).")
        if target == "C":
            return celsius
        if target == "F":
            return celsius * 9.0 / 5.0 + 32.0
        return celsius + 273.15

    if category not in FACTORS:
        raise ValueError(f"Unsupported category: {category}")
    source = normalize_unit(category, from_unit)
    target = normalize_unit(category, to_unit)
    factors = FACTORS[category]
    if source not in factors:
        raise ValueError(f"Unsupported {category} unit: {from_unit}")
    if target not in factors:
        raise ValueError(f"Unsupported {category} unit: {to_unit}")
    return number * factors[source] / factors[target]


def available_units(category):
    category = category.lower()
    if category == "temperature":
        return ["C", "F", "K"]
    if category not in FACTORS:
        raise ValueError(f"Unsupported category: {category}")
    return list(FACTORS[category].keys())


def batch_convert(input_csv, output_csv):
    source = Path(input_csv)
    if not source.is_file():
        raise FileNotFoundError(f"Input CSV not found: {source}")
    with source.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"value", "category", "from_unit", "to_unit"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain value, category, from_unit, to_unit columns.")
        rows = list(reader)
        fields = list(reader.fieldnames)
    output_rows = []
    for index, row in enumerate(rows, start=2):
        try:
            result = convert(row["value"], row["category"], row["from_unit"], row["to_unit"])
            output_rows.append({**row, "result": result, "status": "success", "error": ""})
        except (ValueError, TypeError) as exc:
            output_rows.append({**row, "result": "", "status": "error", "error": f"Row {index}: {exc}"})
    destination = Path(output_csv)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields + ["result", "status", "error"])
        writer.writeheader()
        writer.writerows(output_rows)
    return len(output_rows)


def main():
    parser = argparse.ArgumentParser(description="Convert length, mass, temperature, speed, volume and time units.")
    parser.add_argument("--category", choices=["length", "mass", "temperature", "speed", "volume", "time"])
    parser.add_argument("--value", type=float)
    parser.add_argument("--from-unit", dest="from_unit")
    parser.add_argument("--to-unit", dest="to_unit")
    parser.add_argument("--list-units", action="store_true")
    parser.add_argument("--input-csv")
    parser.add_argument("--output-csv", default="outputs/batch_results.csv")
    args = parser.parse_args()
    try:
        if args.list_units:
            if not args.category:
                parser.error("--list-units requires --category.")
            print("Supported units:", ", ".join(available_units(args.category)))
            return 0
        if args.input_csv:
            count = batch_convert(args.input_csv, args.output_csv)
            print(f"Processed {count} rows. Results saved to {Path(args.output_csv).resolve()}")
            return 0
        missing = [name for name, val in [("--category", args.category), ("--value", args.value), ("--from-unit", args.from_unit), ("--to-unit", args.to_unit)] if val is None]
        if missing:
            parser.error("Missing required options: " + ", ".join(missing))
        result = convert(args.value, args.category, args.from_unit, args.to_unit)
        print(f"{args.value:g} {args.from_unit} = {result:.6g} {args.to_unit}")
        return 0
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
