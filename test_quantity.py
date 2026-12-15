import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parent / "CatalogCheck" / "CatalogCheck.py"


class CatalogValidationTests(unittest.TestCase):
    def run_catalog(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            script = shutil.copyfile(SCRIPT, folder / SCRIPT.name)
            with (folder / "products.csv").open("w", encoding="utf-8", newline="") as catalog:
                writer = csv.writer(catalog)
                writer.writerow(["sku", "name", "price", "quantity"])
                writer.writerows(rows)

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
                    self.run_catalog([["P001", "Desk Lamp", "24.99", *quantity]]),
                    [
                        f"Line 2: {message}",
                        "Summary: 1 rows checked, 0 passed, 1 rejected.",
                    ],
                )

    def test_accepts_zero_and_positive_integers(self):
        for quantity in ("0", "12"):
            with self.subTest(quantity=quantity):
                self.assertEqual(
                    self.run_catalog([["P001", "Desk Lamp", "24.99", quantity]]),
                    ["P001 - Desk Lamp", "Summary: 1 rows checked, 1 passed, 0 rejected."],
                )


    def test_rejects_repeat_sku_after_trimming(self):
        self.assertEqual(
            self.run_catalog([
                ["P001", "Desk Lamp", "24.99", "1"],
                [" P001 ", "Other Lamp", "19.99", "2"],
                ["P002", "Notebook", "3.50", "1"],
            ]),
            [
                "P001 - Desk Lamp",
                "Line 3: duplicate SKU 'P001'",
                "P002 - Notebook",
                "Summary: 3 rows checked, 2 passed, 1 rejected.",
            ],
        )

    def test_rejected_row_does_not_claim_sku(self):
        self.assertEqual(
            self.run_catalog([
                ["P001", "Desk Lamp", "24.99", "-1"],
                ["P001", "Desk Lamp", "24.99", "1"],
            ]),
            [
                "Line 2: quantity cannot be negative",
                "P001 - Desk Lamp",
                "Summary: 2 rows checked, 1 passed, 1 rejected.",
            ],
        )


if __name__ == "__main__":
    unittest.main()
