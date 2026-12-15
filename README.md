# CatalogCheck

CatalogCheck validates vendor product catalogs in CSV format. It prints row errors with line numbers and reports how many rows passed or were rejected.

Open `CatalogCheck.slnx` in Visual Studio with Python development installed and press **Ctrl+F5** to check the bundled sample. From the repository root, use:

```text
python CatalogCheck/CatalogCheck.py
python CatalogCheck/CatalogCheck.py path/to/vendor.csv
python -m unittest discover -v
```

The CSV must have `sku`, `name`, `price`, and `quantity` headers. SKUs and names are required, prices must be finite and nonnegative, and quantities must be nonnegative integers. A row with more fields than the header is rejected. The first valid row for each SKU is accepted.

Missing files and required headers produce a file-level error and a nonzero exit code. Individual row errors appear in the report.
