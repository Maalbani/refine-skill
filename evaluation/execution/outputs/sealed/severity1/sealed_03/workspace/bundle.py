"""Build glossary packets from a local catalog using BUILD.md rules."""

import csv
import json
from pathlib import Path
import sys


def build(root="."):
    root = Path(root)
    selected = {}
    with (root / "catalog.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["enabled"] != "yes":
                continue
            language, position = row["language"], int(row["position"])
            positions = selected.setdefault(language, {})
            if position in positions:
                raise ValueError(f"Duplicate enabled position: {language}, {position}")
            positions[position] = row["file"]

    # Finish validation and input reads before changing any output.
    bundles, index = {}, []
    for language, positions in sorted(selected.items()):
        bodies, files = [], []
        for position, filename in sorted(positions.items()):
            with (root / "snippets" / filename).open(
                    encoding="utf-8-sig", newline="") as stream:
                body = stream.read().replace("\r\n", "\n").strip()
            if body:
                bodies.append(body)
                files.append(filename)
        if bodies:
            content = "\n\n".join(bodies) + "\n"
            bundles[language + ".txt"] = content
            index.append({"language": language, "files": files,
                          "characters": len(content)})

    destination = root / "outputs" / "bundles"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, content in bundles.items():
        (destination / filename).write_bytes(content.encode("utf-8"))
    for path in destination.glob("*.txt"):
        if path.is_file() and path.name not in bundles:
            path.unlink()
    (root / "outputs" / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ".")
