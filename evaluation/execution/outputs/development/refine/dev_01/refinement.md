```text
Goal: Fix shipment.py and regenerate current.json from input.csv.
Why: Keep the existing dashboard fed with contract-compliant shipment totals.
Context: shipment.py, input.csv and docs/contract.md; preserve CLI, summarize(rows), SCHEMA_VERSION=1 and display_sku behavior.
Done when: Apply the documented whitespace, status, quantity and cancelled-row rules; retain zero/negative totals, sort case-sensitive SKUs, pass contract checks and generate current.json.
Deliver: Updated workspace/shipment.py, workspace/current.json, focused local regression tests, and execution.md with checks.
Out of scope: Input, contract and dashboard configuration changes; dependencies or dashboard redesign.
Assumptions (correct me if wrong): None.
Open questions: None.
```

Existing authorization covers local edits and checks; proceeding.
