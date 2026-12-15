import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

parser = argparse.ArgumentParser(description="Validate a product catalog CSV.")
parser.add_argument("catalog", nargs="?", type=Path, default=Path(__file__).with_name("products.csv"))
catalog_path = parser.parse_args().catalog

total_rows = 0
passed_rows = 0
accepted_skus = set()

try:
    catalog_file = catalog_path.open(encoding="utf-8-sig", newline="")
except FileNotFoundError:
    raise SystemExit(f"Catalog file not found: {catalog_path}") from None

with catalog_file as catalog:
    reader = csv.DictReader(catalog)
    required_columns = ("sku", "name", "price", "quantity")
    missing_columns = [column for column in required_columns if column not in (reader.fieldnames or [])]
    if missing_columns:
        raise SystemExit(f"Missing CSV columns: {', '.join(missing_columns)}")
    for product in reader:
        total_rows += 1
        if None in product:
            print(f"Line {reader.line_num}: too many fields")
            continue
        sku = (product.get("sku") or "").strip()
        if not sku:
            print(f"Line {reader.line_num}: missing SKU")
            continue

        name = (product.get("name") or "").strip()
        if not name:
            print(f"Line {reader.line_num}: missing name")
            continue

        price_text = (product.get("price") or "").strip()
        if not price_text:
            print(f"Line {reader.line_num}: missing price")
            continue

        try:
            price = Decimal(price_text)
        except InvalidOperation:
            print(f"Line {reader.line_num}: invalid price {price_text!r}")
            continue

        if not price.is_finite():
            print(f"Line {reader.line_num}: invalid price {price_text!r}")
            continue

        if price < 0:
            print(f"Line {reader.line_num}: price cannot be negative")
            continue

        quantity_text = (product.get("quantity") or "").strip()
        if not quantity_text:
            print(f"Line {reader.line_num}: missing quantity")
            continue

        try:
            quantity = int(quantity_text)
        except ValueError:
            print(f"Line {reader.line_num}: quantity must be a whole number")
            continue

        if quantity < 0:
            print(f"Line {reader.line_num}: quantity cannot be negative")
            continue

        if sku in accepted_skus:
            print(f"Line {reader.line_num}: duplicate SKU {sku!r}")
            continue

        accepted_skus.add(sku)
        passed_rows += 1
        print(f"{sku} - {product['name']}")

rejected_rows = total_rows - passed_rows
print(f"Summary: {total_rows} rows checked, {passed_rows} passed, {rejected_rows} rejected.")
