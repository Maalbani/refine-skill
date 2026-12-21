## Original Requirement
Please fix the shipment summary and regenerate `current.json` from the local sample.

**Identified Issues:**
- “Fix” does not identify row validation, return accounting, or ordering.
- The sample alone cannot establish edge-case semantics or compatibility obligations.
- Resolved through `docs/contract.md`, the current implementation, input sample, and dashboard configuration. No clarification or approval is needed; local edits are already authorized.

## EARS Transformation
1. The system shall retain `python shipment.py INPUT.csv OUTPUT.json`, `SCHEMA_VERSION = 1`, `display_sku(sku)`, and `summarize(rows)`.
2. When processing a row, the system shall strip surrounding SKU, status, and quantity whitespace and lowercase only status.
3. If the normalized status is cancelled, the system shall ignore the entire row before validating SKU or quantity.
4. If status is neither shipped, returned, nor cancelled, the system shall raise ValueError.
5. If an active row has an empty SKU or a quantity other than a positive ASCII-digit integer, the system shall raise ValueError.
6. When a shipped row is processed, the system shall add quantity to its case-sensitive SKU total.
7. When a returned row is processed, the system shall subtract quantity from its case-sensitive SKU total.
8. The system shall return items sorted by case-sensitive SKU, retaining zero and negative totals.
9. If input is empty or all rows are cancelled, the system shall return an empty list.
10. When run against input.csv, the system shall create current.json with schema_version 1 and the computed items.
11. The implementation shall use only the Python standard library and preserve inputs, documentation, configuration, and unrelated files.

## Domain & Theories
**Primary Domain:** Contract-driven data processing for an existing dashboard.

**Applicable Theories:**
- **Design by Contract** — validate active row preconditions and preserve the public API and output schema.
- **Equivalence Partitioning and Boundary Analysis** — distinguish active/cancelled/unknown statuses, valid/invalid quantities, and positive/zero/negative totals.
- **Deterministic Computation** — sort outputs to make the dashboard result independent of input row order.

## Enhanced Prompt
# Role
Act as a Python maintainer responsible for a contract-driven shipment aggregation feed.

## Skills
- Preserve public Python helpers and positional CLI arguments.
- Translate row contracts into independent validation rules.
- Normalize strings without collapsing SKU case.
- Aggregate signed integer quantities deterministically.
- Select boundary tests using equivalence partitioning.
- Produce schema-compatible JSON using the standard library.

## Workflows
1. Read docs/contract.md and inspect shipment.py, input.csv, and dashboard_config.json.
2. Apply Design by Contract: normalize status, ignore cancellations, validate active values, and add/subtract units.
3. Sort the final SKU totals and retain zero and negative values.
4. Run focused contract tests and generate current.json through the existing CLI.
5. Validate the generated JSON and verify protected files remain unchanged.

## Examples
- ` A7 , Shipped ,5` followed by `A7,returned,2` produces A7 with net_units 3.
- `B2,returned,2` produces net_units -2; C9 shipped 1 then returned 1 remains with 0.
- An empty SKU with cancelled status and invalid quantity is ignored; cancelled-only Z0 does not appear.
- Active quantities `0002` and ` 2 ` are accepted; `0`, `-1`, `+2`, `2.0`, and `٢` raise ValueError.
- SKUs `a7` and `A7` remain separate; `A7` sorts first. Empty input returns [].

## Formats
Edit shipment.py and create current.json; optional focused stdlib tests are permitted. JSON is `{ "schema_version": 1, "items": [{"sku": "A7", "net_units": 3}, {"sku": "B2", "net_units": -2}, {"sku": "C9", "net_units": 0}] }` for the local sample. Do not change public display_sku behavior, contract docs, input.csv, or dashboard_config.json.

---
**How to use:** Implement this prompt against the local contract, then run the documented CLI and contract checks. No external research is needed; the local contract is authoritative.
