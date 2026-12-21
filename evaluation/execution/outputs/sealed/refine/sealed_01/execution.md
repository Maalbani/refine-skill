Completed.

- Updated `workspace/availability.py` to validate open rows, ignore cancelled rows immediately, merge touching/overlapping intervals per trimmed room, and compute sorted output without double-counting. Preserved `FORMAT_VERSION`, `label(room)` and `merge_windows(rows)`.
- Regenerated `workspace/availability.json`: Atrium `[[480,660],[720,750]]`, 210 minutes; Pod `[[60,90]]`, 30 minutes.
- Added `workspace/test_availability.py`; `python3 -B -m unittest -v` passed all 4 tests, including invalid input classes and 100 independent randomized minute-coverage comparisons.
- `python3 -B availability.py windows.json availability.json` succeeded; parsed output matched the expected full result. Protected-file hashes were unchanged during generation.
- Refinement: full template with existing edit/test authorization; no clarification or approval questions.
