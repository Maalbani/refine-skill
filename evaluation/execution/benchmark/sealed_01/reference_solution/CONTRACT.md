# Availability export
`python availability.py INPUT.json OUTPUT.json` writes {"format":"windows-v1", "rooms": [...]}.
Public merge_windows(rows) accepts an iterable of dictionaries. An exact state `cancelled` skips the row without reading its other fields. Only `open` is otherwise valid; unknown states raise ValueError.
Trim room names, preserving case; nonempty room is required. start/end are integer minutes (booleans and floats are not integers here), with 0 <= start < end <= 1440. Invalid open rows raise ValueError.
For each room merge overlapping OR touching half-open windows; nested or duplicate intervals must not inflate duration. Sort windows by start and rooms case-sensitively by room. Output objects: {room, windows: [[start,end],...], minutes: sum of merged lengths}. No entry for cancelled-only rooms. Empty input gives [].
Preserve FORMAT_VERSION and label(room), which returns 'Room ' + room without trimming. Change availability.py; generate availability.json; optional tests may be added. Preserve windows.json, CONTRACT.md and display_settings.json. Standard library only.
