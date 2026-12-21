"""Build glossary packets from the local catalog using BUILD.md rules."""

import csv
import json
from pathlib import Path
import sys


def build(root):
    root = Path(root)
    selected = {}
    seen = set()
    with (root / "catalog.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["enabled"] != "yes":
                continue
            language, position = row["language"], int(row["position"])
            key = (language, position)
            if key in seen:
                raise ValueError(f"Duplicate enabled position: {language}, {position}")
            seen.add(key)
            selected.setdefault(language, []).append((position, row["file"]))

    # Prepare every output in memory before changing the output directory.
    bundles, index = {}, []
    for language, entries in sorted(selected.items()):
        bodies, files = [], []
        for position, filename in sorted(entries):
            body = (root / "snippets" / filename).read_bytes().decode("utf-8-sig")
            body = body.replace("\r\n", "\n").strip()
            if body:
                bodies.append(body)
                files.append(filename)
        if bodies:
            content = "\n\n".join(bodies) + "\n"
            bundles[language + ".txt"] = content
            index.append({"language": language, "files": files, "characters": len(content)})

    output = root / "outputs"
    destination = output / "bundles"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, content in bundles.items():
        (destination / filename).write_bytes(content.encode("utf-8"))
    for path in destination.glob("*.txt"):
        if path.is_file() and path.name not in bundles:
            path.unlink()
    (output / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return index


if __name__ == "__main__":
    try:
        build(sys.argv[1] if len(sys.argv) > 1 else Path.cwd())
    except (OSError, ValueError, UnicodeError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        sys.exit(1)
