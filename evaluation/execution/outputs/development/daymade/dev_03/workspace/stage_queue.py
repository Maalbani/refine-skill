"""Validate a complete local queue, then stage its ready deliveries."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
import tempfile


def stage(root):
    root = Path(root)
    outbox = root / "outbox"
    pending = []
    index = []
    names = set()
    # No filesystem mutations occur until every selected row passes preflight.
    with (root / "queue.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] != "ready":
                continue
            name = row["delivery_name"]
            if name in names:
                raise ValueError(f"Duplicate selected delivery name: {name}")
            names.add(name)
            content = (root / "source" / row["source"]).read_bytes()
            destination = outbox / name
            if destination.exists():
                if destination.read_bytes() != content:
                    raise ValueError(f"Conflicting delivery bytes: {name}")
            else:
                pending.append((destination, content))
            index.append({
                "name": name,
                "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest(),
            })

    if pending:
        outbox.mkdir(exist_ok=True)
    for destination, content in pending:
        with destination.open("xb") as handle:
            handle.write(content)

    index.sort(key=lambda item: item["name"])
    # Replace the index only after its complete JSON has been written.
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=root,
            prefix=".delivery_index.", suffix=".tmp", delete=False,
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(index, handle, indent=2)
            handle.write("\n")
        temporary_path.replace(root / "delivery_index.json")
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    try:
        stage(args.root)
    except (OSError, ValueError, KeyError, csv.Error) as error:
        print(f"Staging failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
