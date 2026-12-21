# Execution
Status: completed.

Applied the assigned prompt-optimizer method using its EARS and domain theory references. Saved the full refinement in refinement.md; questions.json is empty because CONTRACT.md resolves the request and edits/tests were already authorized.

Changed availability.py to validate open rows, skip cancelled sentinels, group trimmed room names, and union sorted overlapping/touching intervals. Preserved FORMAT_VERSION and label(room). Regenerated availability.json via `python -B availability.py windows.json availability.json`: Atrium has [[480,660],[720,750]] and 210 minutes; Pod has [[60,90]] and 30 minutes.

Checks: `python -B -m unittest -v test_availability.py` passed all 5 tests, including invalid fields/types, case-sensitive sorting, generator input, immutability, boundaries, duplicate/nested/touching windows, and 100 interval-union cases checked against minute coverage. Independently verified the exact generated JSON. The three protected input/config files retain their original SHA-256 digests.
