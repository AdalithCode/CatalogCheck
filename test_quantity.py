import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parent / "CatalogCheck" / "CatalogCheck.py"


class QuantityValidationTests(unittest.TestCase):
    def run_catalog(self, quantity):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            script = shutil.copyfile(SCRIPT, folder / SCRIPT.name)
            with (folder / "products.csv").open("w", encoding="utf-8", newline="") as catalog:
                writer = csv.writer(catalog)
                writer.writerow(["sku", "name", "price", "quantity"])
                writer.writerow(["P001", "Desk Lamp", "24.99", *quantity])

            result = subprocess.run(
                [sys.executable, str(script)],
                check=True,
                capture_output=True,
                text=True,
            )
        return result.stdout.splitlines()

    def test_rejects_missing_or_invalid_quantities(self):
        cases = [
            ([], "missing quantity"),
            ([""], "missing quantity"),
            (["   "], "missing quantity"),
            (["abc"], "quantity must be a whole number"),
            (["2.5"], "quantity must be a whole number"),
            (["-2"], "quantity cannot be negative"),
        ]
        for quantity, message in cases:
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    self.run_catalog(quantity),
                    [
                        f"Line 2: {message}",
                        "Summary: 1 rows checked, 0 passed, 1 rejected.",
                    ],
                )

    def test_accepts_zero_and_positive_integers(self):
        for quantity in ("0", "12"):
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    self.run_catalog([quantity]),
                    ["P001 - Desk Lamp", "Summary: 1 rows checked, 1 passed, 0 rejected."],
                )


if __name__ == "__main__":
    unittest.main()
