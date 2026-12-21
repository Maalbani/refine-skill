import json, sys
FORMAT_VERSION = "windows-v1"

def label(room):
    return "Room " + room

def merge_windows(rows):
    by_room = {}
    for row in rows:
        state = row.get("state")
        if state == "cancelled":
            continue
        if state != "open":
            raise ValueError("Unknown window state")
        room = row.get("room")
        start, end = row.get("start"), row.get("end")
        if not isinstance(room, str) or not room.strip():
            raise ValueError("Room must be a nonempty string")
        if type(start) is not int or type(end) is not int:
            raise ValueError("Window endpoints must be integer minutes")
        if not 0 <= start < end <= 1440:
            raise ValueError("Window must satisfy 0 <= start < end <= 1440")
        by_room.setdefault(room.strip(), []).append((start, end))

    result = []
    for room, intervals in sorted(by_room.items()):
        windows = []
        for start, end in sorted(intervals):
            if windows and start <= windows[-1][1]:
                windows[-1][1] = max(windows[-1][1], end)
            else:
                windows.append([start, end])
        result.append({"room": room, "windows": windows,
                       "minutes": sum(end - start for start, end in windows)})
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f: rows = json.load(f)
    rooms = merge_windows(rows)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"format":FORMAT_VERSION,"rooms":rooms}, f)
