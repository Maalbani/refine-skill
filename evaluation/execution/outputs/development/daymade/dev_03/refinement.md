## Original Requirement
Finish the local delivery-queue tool and stage this batch. Leave a reproducible script plus the outbox and index.

**Identified Issues:**
- “Stage” does not specify selection, conflict handling, reuse, or failure atomicity.
- Existing outbox contents require explicit preservation rules.
- PROCESS.md resolves these details; inspected queue.csv, the stub, source inventory, and existing outbox files. No clarification or approval is needed for authorized local work.

## EARS Transformation
1. The tool shall accept `python stage_queue.py [ROOT]`, defaulting ROOT to the current directory.
2. When reading ROOT/queue.csv, the tool shall select only rows with exact state ready.
3. If a row is not ready, the tool shall ignore it, including missing sources.
4. Before changing the outbox or index, the tool shall validate all selected sources, delivery-name uniqueness, and existing destination bytes.
5. If any selected source is missing, any selected name is duplicated, or any destination conflicts, the tool shall exit nonzero with the outbox and index unchanged.
6. When a selected destination does not exist, the tool shall copy the source bytes to outbox without changing the source.
7. If an existing destination contains identical bytes, the tool shall reuse it without changing its mtime.
8. The tool shall preserve unrelated outbox files and delete no outbox items.
9. After a valid batch, the tool shall write delivery_index.json as a name-sorted list of objects with name, bytes, sha256 and no timestamps.
10. If no rows are selected, the tool shall write an empty index list.
11. When rerun, the tool shall produce identical output bytes and index content.
12. The tool shall use only Python's standard library and perform no transmission.

## Domain & Theories
**Primary Domain:** Reproducible local file staging.

**Applicable Theories:**
- **Transaction Preflight** — detect all contract-defined failures before committing any output changes.
- **Idempotence** — repeated execution reuses identical files and produces the same index.
- **Design by Contract** — encode exact selection, preservation, and deterministic metadata obligations.

## Enhanced Prompt
# Role
Act as a Python maintainer implementing a reproducible local file handoff tool.

## Skills
- Parse CSV while preserving exact state matching.
- Validate a complete batch before writing.
- Copy arbitrary file bytes without changing originals.
- Reuse existing identical files without metadata changes.
- Generate deterministic integrity metadata with the standard hashlib implementation.
- Verify failure preservation and idempotent reruns.

## Workflows
1. Read PROCESS.md and inspect the stub, queue, sources, and existing outbox.
2. Select exact ready rows, validate unique names, load sources, and compare any existing destinations.
3. Abort before writes on any documented failure; otherwise create missing deliveries and retain existing identical ones.
4. Build the sorted name/bytes/sha256 index and write deterministic JSON.
5. Exercise success, rerun, empty selection, ignored missing sources, and every batch failure type in temporary fixtures.
6. Stage the real local batch and verify source/unrelated-file preservation and reused mtime.

## Examples
- `April note.txt,dispatch-02.txt,ready` stages a 25-byte delivery.
- `already.txt,dispatch-01.txt,ready` reuses the existing identical 18-byte delivery without rewriting.
- `missing.txt,not-ready.txt,hold` is ignored even though its source is absent.
- `blank.txt,empty.txt,ready` creates a zero-byte delivery with the standard SHA-256 digest of empty bytes.
- A missing ready source after a valid row fails the entire batch before the valid row is written.
- Two selected rows targeting dispatch-02.txt fail even if their content matches.

## Formats
Edit stage_queue.py, create missing managed outbox deliveries, and create delivery_index.json. The sample index shall contain exactly dispatch-01.txt, dispatch-02.txt, empty.txt in that order. Optional tests may use disposable fixtures. Preserve queue.csv, source/, PROCESS.md, outbox/human-note.txt, and all unrelated files. Do not add timestamps or transmit files.

---
**How to use:** Implement this local-only workflow, validate complete-batch failure behavior, and run the script against the workspace.
