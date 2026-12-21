## Original Requirement
Complete the local glossary packet builder and refresh its generated bundles and index from this catalog.

Prior context: preserve snippet interior text, remove stale generated language packets, retain the human README, and follow BUILD.md. Local edits and checks are approved.

**Identified Issues:** Selection semantics, numeric ordering, Unicode counts, whitespace handling and pre-write failure behavior need explicit acceptance criteria. BUILD.md supplies them; no additional question is needed.

## EARS Transformation
1. When invoked as python bundle.py [ROOT], the builder shall use ROOT or default to the current directory.
2. The builder shall select catalog rows only when enabled is exactly `yes`.
3. If a row is disabled, the builder shall ignore its referenced file and position.
4. When rows are enabled, the builder shall parse integer positions and sort numerically within each language.
5. If enabled rows share (language, position), the builder shall fail nonzero before any output changes, including when either snippet is empty.
6. If an enabled file is missing, the builder shall fail nonzero before any output changes.
7. The builder shall decode UTF-8 with optional BOM, normalize CRLF to LF and strip only outer whitespace.
8. The builder shall preserve every remaining interior character and line break.
9. If a stripped snippet is empty, the builder shall omit it from bundle text and contributing filenames.
10. For each nonempty language, the builder shall join ordered bodies with exactly one blank line and append exactly one LF.
11. The index shall be sorted by language with language/files/characters fields; characters shall count Unicode characters in the final text, including newlines.
12. On successful generation, the builder shall delete stale *.txt in outputs/bundles/ and preserve other files there and all outputs/manual/ files.
13. If selection is empty, the builder shall remove all generated .txt and write [].
14. The builder shall produce deterministic output using only the standard library and preserve catalog, snippets, BUILD.md and human files.

## Domain & Theories
**Primary Domain:** Information architecture and deterministic text publishing.
- **LATCH (Category and order)** groups languages and respects numeric snippet positions.
- **Information Foraging Theory** supports a compact language index listing the exact contributing source files, making provenance easy to locate.

## Enhanced Prompt
### Role
Act as a Python text-publishing maintainer implementing a local multilingual glossary packet builder.

### Skills
- Translate output ownership into bounded edits.
- Apply LATCH grouping and numeric ordering.
- Preserve Unicode and interior whitespace exactly.
- Validate all selected inputs before mutation.
- Create deterministic text and JSON artifacts.
- Expose contributing sources through an index grounded in Information Foraging Theory.

### Workflows
1. Read BUILD.md and catalog.csv; inspect snippets and existing owned outputs.
2. Collect enabled rows, reject duplicate numeric language-position pairs, then load all inputs before output changes.
3. Normalize only the prescribed BOM, CRLF and outer whitespace; discard empty bodies.
4. Prepare each exact bundle and its character count in memory.
5. Write current generated bundles and index; remove stale generated .txt files while preserving human files.
6. Check content, ordering, Unicode counts, repeated-run determinism, empty selection and unchanged outputs on required failures.

### Examples
- French positions 3 and 20 must appear in that order despite CSV order; retain the blank line inside fr-one.txt.
- English keeps the two spaces in `Pear  : another fruit.`.
- Disabled es/missing.txt is ignored; empty it/blank.txt yields no Italian packet.
- An enabled missing file or two enabled fr position 3 rows must leave the entire existing output tree unchanged.
- outputs/bundles/old.txt is removed; outputs/bundles/README.md and outputs/manual/checklist.txt survive.

### Formats
Edit bundle.py and generated outputs/index.json and outputs/bundles/*.txt only, with optional focused tests. Bundle files are UTF-8 with LF separators; index is a language-sorted JSON list. Record implementation and checks in execution.md.

---
**How to use:** Implement this prompt locally; validate the failure guarantees before running the builder on the actual catalog. No new assumptions are needed.
