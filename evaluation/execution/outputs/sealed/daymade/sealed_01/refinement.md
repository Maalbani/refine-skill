## Original Requirement
The room-availability export double-counts time. Repair it and regenerate `availability.json` from `windows.json`.

Prior context: preserve the display layer's public API and format; use CONTRACT.md; local edits and tests are approved.

**Identified Issues:** The rough request does not define overlap, adjacency, validation, cancelled rows, or ordering. CONTRACT.md resolves all of these, so no clarification or further approval is needed.

## EARS Transformation
1. The module shall preserve FORMAT_VERSION = "windows-v1" and label(room), including untrimmed label input.
2. When merge_windows receives an iterable of dictionaries, it shall skip an exactly `cancelled` row without inspecting other fields.
3. If a row's state is neither `cancelled` nor `open`, the function shall raise ValueError.
4. When an open row is processed, the function shall trim the room string and preserve case.
5. If an open row has a missing/empty room, a non-integer start/end (including booleans or floats), or violates 0 <= start < end <= 1440, the function shall raise ValueError.
6. For each room the function shall union overlapping and touching half-open intervals without double-counting nested or duplicate intervals.
7. The function shall sort rooms case-sensitively and windows by start.
8. The function shall return room/windows/minutes objects, with minutes equal to the sum of merged interval lengths.
9. If input is empty or contains only cancelled rows, the function shall return [].
10. When the CLI receives input/output paths, it shall export the existing format/rooms envelope.
11. The work shall preserve windows.json, CONTRACT.md and display_settings.json, and use only the standard library.

## Domain & Theories
**Primary Domain:** Interval aggregation with a stable display interface.
- **LATCH (Category and Time)** organizes records by exact trimmed room, then start minute.
- **Jakob's Law** supports retaining familiar consumer-facing names and output shape. It does not introduce UI changes.

## Enhanced Prompt
### Role
Act as a Python maintainer repairing a facilities interval export used by an existing display module.

### Skills
- Translate contracts into atomic EARS requirements.
- Apply LATCH grouping and chronological ordering.
- Validate integer bounds and sentinel states.
- Compute half-open interval unions.
- Preserve public API expectations under Jakob's Law.
- Verify outputs and input immutability with standard-library tools.

### Workflows
1. Read CONTRACT.md, availability.py and windows.json; resolve behavior from the local contract.
2. Implement validation before room grouping, skipping cancelled rows first.
3. Sort each group's intervals, merge overlap/touching, then compute merged duration.
4. Regenerate availability.json through the documented CLI.
5. Check examples, generators, boundaries, invalid inputs and compatibility; preserve unrelated files.

### Examples
- Atrium [480,570], [540,600], [600,660], [720,750] becomes [[480,660],[720,750]], 210 minutes.
- Pod [60,90] contributes 30 minutes.
- [0,100], [20,30], [0,100] in one room contributes 100 minutes.
- {"state":"cancelled"} is ignored; an open interval with start=true raises ValueError.

### Formats
Edit availability.py, generate availability.json with the original JSON envelope, and optionally add focused tests. Keep FORMAT_VERSION and label behavior. Report changes and checks in execution.md.

---
**How to use:** Implement the enhanced prompt against this workspace; the EARS list supplies acceptance criteria. No assumptions beyond CONTRACT.md are required.
