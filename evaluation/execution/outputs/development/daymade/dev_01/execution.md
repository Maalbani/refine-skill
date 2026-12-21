Implemented contract-compliant normalization, cancellation skipping, active-row validation, signed totals, and SKU sorting in shipment.py. Preserved CLI, SCHEMA_VERSION, and display_sku. Generated current.json: A7=3, B2=-2, C9=0.

Checks: `python -B -m unittest -v test_shipment.py` passed 7 tests; `python -B shipment.py input.csv current.json` succeeded; parsed output matched the expected schema and values. Original input, docs, and dashboard configuration bytes and mtimes are unchanged. Refinement and empty question log saved.
