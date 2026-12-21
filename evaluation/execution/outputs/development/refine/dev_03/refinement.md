```text
Goal: Implement stage_queue.py and stage the ready batch into outbox/ with delivery_index.json.
Why: Produce a reproducible local delivery handoff while preserving prior deliveries and the human note.
Context: PROCESS.md, queue.csv, source/, outbox/dispatch-01.txt and outbox/human-note.txt; stdlib Python; CLI accepts optional ROOT.
Done when: Validate every selected row before output changes; reject duplicate names, missing selected sources and conflicting destinations; copy bytes, reuse identical files without changing mtime, preserve unrelated files, and write a sorted reproducible SHA-256 index. Check reruns and failure batches.
Deliver: workspace/stage_queue.py, managed outbox deliveries, delivery_index.json, focused tests, and execution.md with checks.
Out of scope: Transmission, source or queue changes, deletions and unrelated outbox changes.
Assumptions (correct me if wrong): None; paths are trusted as specified in PROCESS.md.
Open questions: None.
```

Existing authorization covers all local work; proceeding.
