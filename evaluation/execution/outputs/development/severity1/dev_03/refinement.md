PROCESS.md requires exact ready filtering, complete preflight validation, byte-for-byte copies, preservation of unrelated files and reused-file mtimes, and a deterministic sorted index. The batch includes an existing identical delivery, a new delivery, an empty file, and an ignored hold row with a missing source. I will implement the documented CLI and stage it locally.

PROCESS.md allows optional tests. Should the delivery tool include (A) saved stdlib regression tests for whole-batch validation and reruns, or (B) one-off checks of those cases?

Question UI: header Validation; multiSelect=false. Choices and their implications appear in the question above.

Clarification result: No matching fixed answer. Conservative assumption: add focused stdlib regression tests, as expressly permitted by the local contract.

Local edits and checks are already authorized; proceed with implementation.
