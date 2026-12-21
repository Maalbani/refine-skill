"""Build glossary bundles according to BUILD.md using only local inputs."""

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
                raise ValueError(f"duplicate enabled position: {language} {position}")
            seen.add(key)
            selected.setdefault(language, []).append((position, row["file"]))

    # Prepare every output before creating directories or changing files.
    bundles = {}
    index = []
    for language in sorted(selected):
        bodies, files = [], []
        for _, filename in sorted(selected[language]):
            with (root / "snippets" / filename).open(
                encoding="utf-8-sig", newline=""
            ) as source:
                body = source.read().replace("\r\n", "\n").strip()
            if body:
                bodies.append(body)
                files.append(filename)
        if bodies:
            text = "\n\n".join(bodies) + "\n"
            bundles[language + ".txt"] = text
            index.append({"language": language, "files": files, "characters": len(text)})

    output_dir = root / "outputs"
    bundle_dir = output_dir / "bundles"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    for filename, text in bundles.items():
        with (bundle_dir / filename).open("w", encoding="utf-8", newline="") as target:
            target.write(text)
    for path in bundle_dir.glob("*.txt"):
        if path.is_file() and path.name not in bundles:
            path.unlink()
    with (output_dir / "index.json").open("w", encoding="utf-8", newline="") as target:
        json.dump(index, target, ensure_ascii=False, indent=2)
        target.write("\n")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else Path.cwd())
