import json, sys
FORMAT_VERSION = "windows-v1"

def label(room):
    return "Room " + room

def merge_windows(rows):
    result = []
    for row in rows:
        if row["state"] == "cancelled": continue
        result.append({"room":row["room"], "windows":[[row["start"],row["end"]]], "minutes":row["end"]-row["start"]})
    return result

if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f: rows = json.load(f)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"format":FORMAT_VERSION,"rooms":merge_windows(rows)}, f)
