import csv
from pathlib import Path

catalog_path = Path(__file__).with_name("products.csv")

with catalog_path.open(encoding="utf-8-sig", newline="") as catalog:
    for product in csv.DictReader(catalog):
        print(f"{product['sku']} - {product['name']}")
