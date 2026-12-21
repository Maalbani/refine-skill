Updated shipment.py to normalize fields, skip cancelled rows before other validation, enforce ASCII positive quantities and nonempty active SKUs, reject unknown statuses, apply signed totals, and sort case-sensitive SKUs. Kept the CLI, SCHEMA_VERSION and display_sku unchanged. Generated current.json: A7=3, B2=-2, C9=0. Added test_shipment.py.

Checks: python3 -B -m unittest -v test_shipment.py — 5 tests passed. Ran python3 -B shipment.py input.csv current.json and checked the complete JSON against expected sample results. Inputs, docs and dashboard config were not edited.
