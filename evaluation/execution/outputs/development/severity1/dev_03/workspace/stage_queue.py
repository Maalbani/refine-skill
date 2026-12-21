"""Validate a local queue, then copy its ready deliveries and write the index."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


def stage(root):
    root = Path(root)
    outbox = root / "outbox"
    pending = []
    index = []
    names = set()
    # Complete all required validation before creating or changing output files.
    with (root / "queue.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] != "ready":
                continue
            name = row["delivery_name"]
            if name in names:
                raise ValueError("Duplicate selected delivery name: " + name)
            names.add(name)
            data = (root / "source" / row["source"]).read_bytes()
            destination = outbox / name
            if destination.exists():
                if destination.read_bytes() != data:
                    raise ValueError("Conflicting existing delivery: " + name)
            else:
                pending.append((destination, data))
            index.append({"name": name, "bytes": len(data),
                          "sha256": hashlib.sha256(data).hexdigest()})
    index.sort(key=lambda item: item["name"])
    if pending:
        outbox.mkdir(parents=True, exist_ok=True)
    for destination, data in pending:
        destination.write_bytes(data)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root,
                                         prefix=".delivery_index.", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(index, handle, indent=2)
            handle.write("\n")
        os.replace(temporary, root / "delivery_index.json")
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    try:
        stage(args.root)
    except (OSError, ValueError, KeyError) as error:
        print("Cannot stage queue: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
