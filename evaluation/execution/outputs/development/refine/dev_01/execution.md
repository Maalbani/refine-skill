# Execution

Updated `workspace/shipment.py` to follow the shipment contract: trim fields, normalize status only, ignore cancelled rows before validating SKU/quantity, validate active rows, subtract returns, retain zero/negative totals and sort case-sensitive SKUs. Preserved the public helper and CLI behavior and schema version. Generated `workspace/current.json` with A7=3, B2=-2 and C9=0.

Checks: `python3 -B -m unittest -v test_shipment.py` passed all five tests, covering iterable input, normalization/case, zero/negative totals, ignored cancelled fields, invalid ASCII/non-ASCII quantities, unknown status, empty SKU/input and public compatibility. Ran `python3 -B shipment.py input.csv current.json` and asserted the complete expected JSON. Inputs, contract and dashboard config were not edited. No clarification or approval question was required under the existing authorization.
