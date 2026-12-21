Triage: new builder implementation with generated-output refresh; use the full template. Existing authorization includes removal of stale generated packets.

```text
Goal: Implement bundle.py and refresh glossary bundles and index from catalog.csv.
Why: Generate reproducible language packets while preserving hand-maintained text and files.
Context: BUILD.md defines selection, ordering, text normalization, output ownership and failure behavior; bundle.py is a stub; catalog.csv includes enabled blank snippets and a disabled missing file; outputs/bundles/old.txt is stale.
Done when: Select exact yes rows, validate all enabled inputs and duplicate positions before output changes, preserve interior text while handling BOM/CRLF/edge whitespace, order numerically, write only nonempty languages and sorted index with Unicode character counts, and remove stale generated .txt files.
Deliver: workspace/bundle.py, workspace/outputs/index.json and generated workspace/outputs/bundles/*.txt; report checks in execution.md.
Out of scope: Catalog/snippet/BUILD.md edits, human README and manual files, external packages.
Assumptions (correct me if wrong): None; use the current directory when ROOT is omitted as BUILD.md requires.
Open questions: none.
```

Running under the existing authorization.
