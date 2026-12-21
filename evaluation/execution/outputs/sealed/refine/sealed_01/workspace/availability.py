import json
import sys

FORMAT_VERSION = "windows-v1"

def label(room):
    return "Room " + room

def merge_windows(rows):
    by_room = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each row must be a dictionary")
        state = row.get("state")
        if state == "cancelled":
            continue
        if state != "open":
            raise ValueError("Unknown window state")
        room, start, end = row.get("room"), row.get("start"), row.get("end")
        if not isinstance(room, str) or not room.strip():
            raise ValueError("An open window requires a nonempty room")
        if type(start) is not int or type(end) is not int:
            raise ValueError("Window bounds must be integer minutes")
        if not 0 <= start < end <= 1440:
            raise ValueError("Window bounds must satisfy 0 <= start < end <= 1440")
        by_room.setdefault(room.strip(), []).append((start, end))

    result = []
    for room, windows in sorted(by_room.items()):
        merged = []
        for start, end in sorted(windows):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        result.append({"room": room, "windows": merged,
                       "minutes": sum(end - start for start, end in merged)})
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        rooms = merge_windows(json.load(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"format": FORMAT_VERSION, "rooms": rooms}, f, indent=2)
        f.write("\n")
