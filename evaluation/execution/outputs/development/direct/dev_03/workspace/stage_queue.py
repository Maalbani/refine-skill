"""Validate a complete delivery batch, then stage it locally."""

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
    deliveries = []
    names = set()
    with (root / "queue.csv").open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            if row["state"] != "ready":
                continue
            name = row["delivery_name"]
            if name in names:
                raise ValueError("Duplicate delivery name: " + name)
            names.add(name)
            payload = (root / "source" / row["source"]).read_bytes()
            destination = outbox / name
            reuse = destination.exists()
            if reuse and destination.read_bytes() != payload:
                raise ValueError("Conflicting destination: " + name)
            deliveries.append((name, payload, reuse))

    # Every selected row has passed validation before any output is changed.
    deliveries.sort(key=lambda item: item[0])
    index = [
        {"name": name, "bytes": len(payload),
         "sha256": hashlib.sha256(payload).hexdigest()}
        for name, payload, _ in deliveries
    ]
    outbox.mkdir(exist_ok=True)
    for name, payload, reuse in deliveries:
        if not reuse:
            (outbox / name).write_bytes(payload)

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
        print("Staging failed: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
