"""Build the glossary packets described in BUILD.md."""
import csv
import json
from pathlib import Path
import sys


def build(root):
    root = Path(root)
    languages = {}
    seen = set()
    # Complete validation and rendering before creating or removing outputs.
    with (root / "catalog.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["enabled"] != "yes":
                continue
            language = row["language"]
            position = int(row["position"])
            key = language, position
            if key in seen:
                raise ValueError(f"Duplicate position: {language} {position}")
            seen.add(key)
            body = (root / "snippets" / row["file"]).read_bytes()
            body = body.decode("utf-8-sig").replace("\r\n", "\n").strip()
            if body:
                languages.setdefault(language, []).append((position, row["file"], body))

    bundles = {}
    index = []
    for language, snippets in sorted(languages.items()):
        snippets.sort(key=lambda item: item[0])
        content = "\n\n".join(item[2] for item in snippets) + "\n"
        bundles[language + ".txt"] = content
        index.append({"language": language, "files": [item[1] for item in snippets],
                      "characters": len(content)})

    output = root / "outputs"
    destination = output / "bundles"
    destination.mkdir(parents=True, exist_ok=True)
    for filename, content in bundles.items():
        (destination / filename).write_bytes(content.encode("utf-8"))
    for path in destination.glob("*.txt"):
        if path.is_file() and path.name not in bundles:
            path.unlink()
    (output / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else Path.cwd())
