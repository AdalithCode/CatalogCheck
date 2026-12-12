import csv
from pathlib import Path

catalog_path = Path(__file__).with_name("products.csv")

with catalog_path.open(encoding="utf-8-sig", newline="") as catalog:
    reader = csv.DictReader(catalog)
    for product in reader:
        sku = (product.get("sku") or "").strip()
        if not sku:
            print(f"Line {reader.line_num}: missing SKU")
            continue

        print(f"{sku} - {product['name']}")
