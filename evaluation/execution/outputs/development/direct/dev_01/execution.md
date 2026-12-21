Updated shipment.py to follow the row contract while preserving the CLI, schema version, and display_sku helper. Regenerated workspace/current.json from input.csv.

Checks passed: CLI output; empty and iterable inputs; trimming, case-sensitive SKU sorting, return subtraction, zero/negative totals, cancelled rows with missing fields, invalid statuses/SKUs, and malformed/nonpositive/non-ASCII quantities. Inputs, docs and dashboard configuration were unchanged.
