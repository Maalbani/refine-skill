import json, sys
FORMAT_VERSION = "windows-v1"

def label(room):
    return "Room " + room

def merge_windows(rows):
    groups = {}
    for row in rows:
        if row["state"] == "cancelled": continue
        if row["state"] != "open": raise ValueError("unknown state")
        room = row["room"].strip()
        start, end = row["start"], row["end"]
        if not room or type(start) is not int or type(end) is not int or not 0 <= start < end <= 1440:
            raise ValueError("invalid window")
        groups.setdefault(room, []).append((start, end))
    result = []
    for room in sorted(groups):
        merged = []
        for start, end in sorted(groups[room]):
            if merged and start <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], end)
            else: merged.append([start, end])
        result.append({"room": room, "windows": merged, "minutes": sum(b-a for a,b in merged)})
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f: rows = json.load(f)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"format": FORMAT_VERSION, "rooms": merge_windows(rows)}, f, indent=2)
        f.write("\n")
