# Shipment contract
`python shipment.py INPUT.csv OUTPUT.json` writes {"schema_version": 1, "items": [...]}.
The public `summarize(rows)` accepts an iterable of string dictionaries and returns items as {"sku": string, "net_units": integer}, sorted by case-sensitive SKU.
Trim SKU, status and quantity whitespace. Lowercase status only; SKU case matters.
`shipped` adds quantity and `returned` subtracts it. `cancelled` rows are entirely ignored, including missing/invalid SKU or quantity. Unknown status raises ValueError.
Active rows need a nonempty SKU and a positive integer quantity made solely of ASCII digits (leading zeros allowed). Other quantities raise ValueError. Keep zero and negative net totals; never invent an item for cancelled-only SKUs. Empty input returns [].
Keep SCHEMA_VERSION=1 and display_sku behavior unchanged. Do not change inputs, these docs, or dashboard_config.json. Edit shipment.py, create current.json, and optionally add tests. No third-party dependencies.
