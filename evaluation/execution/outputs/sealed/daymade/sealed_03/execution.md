# Execution
Status: completed.

Applied the assigned prompt-optimizer method using EARS and domain theory references. Saved refinement.md and empty questions.json; BUILD.md supplies all needed rules and local work was authorized.

Implemented bundle.py with exact enabled filtering, numeric ordering, duplicate validation, UTF-8/BOM reading, CRLF normalization, outer-only stripping, empty omission, pre-write input validation, deterministic index generation and stale generated-file removal. Generated en.txt (40 characters), fr.txt (69 characters), and outputs/index.json; removed stale old.txt. Preserved interior spacing, French accents and internal blank lines.

Checks: `python -B -m unittest -v test_bundle.py` passed all 4 tests covering exact text/index ordering, Unicode counts, disabled missing files, non-exact enabled values, empty snippets, default/explicit ROOT, empty selection, deterministic reruns, and nonzero failure with byte-identical outputs for missing enabled input and duplicate positions involving empty snippets. Ran `python -B bundle.py`, checked exact final contents and filename provenance, and verified a repeated build is byte-identical. All eight protected source/human files retain their original SHA-256 digests.
