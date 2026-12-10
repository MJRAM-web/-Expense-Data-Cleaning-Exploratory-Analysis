import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from converter import convert, available_units, batch_convert


class UnitConverterTests(unittest.TestCase):
    def test_length_km_to_m(self):
        self.assertAlmostEqual(convert(5, "length", "km", "m"), 5000)

    def test_mass_g_to_kg(self):
        self.assertAlmostEqual(convert(2500, "mass", "g", "kg"), 2.5)

    def test_temperature_c_to_f(self):
        self.assertAlmostEqual(convert(100, "temperature", "C", "F"), 212)

    def test_negative_forty_boundary(self):
        self.assertAlmostEqual(convert(-40, "temperature", "C", "F"), -40)

    def test_absolute_zero(self):
        self.assertAlmostEqual(convert(-273.15, "temperature", "C", "K"), 0)

    def test_below_absolute_zero_rejected(self):
        with self.assertRaises(ValueError):
            convert(-273.16, "temperature", "C", "K")

    def test_speed_mph_to_kmh(self):
        self.assertAlmostEqual(convert(60, "speed", "mph", "km/h"), 96.56064, places=5)

    def test_same_unit_conversion(self):
        self.assertAlmostEqual(convert(12.5, "length", "m", "m"), 12.5)

    def test_unsupported_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert(1, "length", "lightyear", "m")

    def test_non_finite_value_rejected(self):
        with self.assertRaises(ValueError):
            convert(float("inf"), "length", "m", "km")

    def test_units_can_be_listed(self):
        self.assertIn("km", available_units("length"))
        self.assertIn("C", available_units("temperature"))

    def test_batch_csv_and_row_error(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.csv"
            output = Path(temp) / "out" / "results.csv"
            source.write_text("value,category,from_unit,to_unit\n5,length,km,m\n1,length,wrong,m\n", encoding="utf-8")
            count = batch_convert(source, output)
            self.assertEqual(count, 2)
            with output.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["status"], "success")
            self.assertEqual(float(rows[0]["result"]), 5000)
            self.assertEqual(rows[1]["status"], "error")


if __name__ == "__main__":
    unittest.main()
