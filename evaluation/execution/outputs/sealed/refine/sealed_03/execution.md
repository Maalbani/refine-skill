Completed.

- Implemented `workspace/bundle.py` with exact enabled selection, numeric ordering, duplicate detection, validation before output changes, BOM/CRLF handling and preserved interior text.
- Generated `workspace/outputs/bundles/en.txt` (40 Unicode characters), `fr.txt` (69 characters), and sorted `workspace/outputs/index.json`. Removed stale generated `old.txt`; no empty Italian bundle was emitted.
- Added `workspace/test_bundle.py`; `python3 -B -m unittest -v` passed all 4 tests. Checks cover text preservation (including an interior standalone CR), Unicode counts, deterministic repeated runs, empty selection, disabled missing input, duplicate empty positions, nonzero failure without output changes, default ROOT, and preservation of human/manual files.
- `python3 -B bundle.py` succeeded; final index counts and newline endings matched bundles. Protected-file hashes were unchanged during generation.
- Refinement: full template using existing authorization for edits and stale generated-file removal; no questions.
