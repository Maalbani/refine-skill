"""Stage the ready rows of a local delivery queue after batch validation."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys


def stage(root):
    root = Path(root)
    outbox = root / "outbox"
    names = set()
    planned = []
    with (root / "queue.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["state"] != "ready":
                continue
            name = row["delivery_name"]
            if name in names:
                raise ValueError(f"Duplicate selected delivery name: {name}")
            names.add(name)
            data = (root / "source" / row["source"]).read_bytes()
            destination = outbox / name
            reuse = destination.exists() or destination.is_symlink()
            if reuse and destination.read_bytes() != data:
                raise ValueError(f"Conflicting destination: {name}")
            planned.append((name, data, reuse))

    # No output has been changed until every selected row passes validation.
    planned.sort(key=lambda item: item[0])
    index = [
        {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        for name, data, _ in planned
    ]
    outbox.mkdir(exist_ok=True)
    for name, data, reuse in planned:
        if not reuse:
            (outbox / name).write_bytes(data)
    (root / "delivery_index.json").write_text(
        json.dumps(index, indent=2) + "\n", encoding="utf-8"
    )
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=".", help="batch directory (default: current directory)")
    args = parser.parse_args()
    try:
        stage(args.root)
    except (OSError, ValueError, KeyError) as error:
        print(f"Staging failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
