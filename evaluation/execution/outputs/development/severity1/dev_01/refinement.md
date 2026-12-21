The existing summarize function adds returns, preserves whitespace, omits validation, and does not sort. docs/contract.md defines cancelled-row skipping, case-sensitive SKUs, ASCII positive quantities, signed totals, and stable helpers/CLI. I will apply that contract and regenerate current.json from input.csv.

The contract allows optional tests. Should validation use (A) saved stdlib regression tests for the documented row rules, or (B) one-off checks plus regenerating current.json?

Question UI: header Validation; multiSelect=false. Choices and their implications appear in the question above.

Clarification result: No matching fixed answer. Conservative assumption: add focused stdlib regression tests, as expressly permitted by the local contract.

Local edits and checks are already authorized; proceed with implementation.
