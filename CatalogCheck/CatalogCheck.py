import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

catalog_path = Path(__file__).with_name("products.csv")

with catalog_path.open(encoding="utf-8-sig", newline="") as catalog:
    reader = csv.DictReader(catalog)
    for product in reader:
        sku = (product.get("sku") or "").strip()
        if not sku:
            print(f"Line {reader.line_num}: missing SKU")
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

        print(f"{sku} - {product['name']}")
