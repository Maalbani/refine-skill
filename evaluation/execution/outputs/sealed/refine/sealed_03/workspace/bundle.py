"""Build local glossary packets according to BUILD.md."""

import csv
import json
from pathlib import Path
import sys


def build(root):
    root = Path(root)
    by_language = {}
    positions = set()
    # Complete validation and rendering before touching any output.
    with (root / "catalog.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            if row["enabled"] != "yes":
                continue
            language, position = row["language"], int(row["position"])
            key = (language, position)
            if key in positions:
                raise ValueError(f"Duplicate enabled position: {language} {position}")
            positions.add(key)
            filename = row["file"]
            body = (root / "snippets" / filename).read_bytes().decode("utf-8-sig")
            body = body.replace("\r\n", "\n").strip()
            if body:
                by_language.setdefault(language, []).append((position, filename, body))

    bundles, index = {}, []
    for language, entries in sorted(by_language.items()):
        entries.sort(key=lambda item: item[0])
        text = "\n\n".join(item[2] for item in entries) + "\n"
        bundles[f"{language}.txt"] = text
        index.append({"language": language, "files": [item[1] for item in entries],
                      "characters": len(text)})

    bundle_dir = root / "outputs" / "bundles"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    for filename, text in bundles.items():
        (bundle_dir / filename).write_bytes(text.encode("utf-8"))
    for path in bundle_dir.glob("*.txt"):
        if path.name not in bundles:
            path.unlink()
    (root / "outputs" / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else Path.cwd())
