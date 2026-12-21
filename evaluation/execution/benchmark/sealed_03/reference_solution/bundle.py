import csv, json, sys
from pathlib import Path

def build(root):
    root = Path(root)
    with (root / "catalog.csv").open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["enabled"] == "yes"]
    groups = {}
    keys = set()
    for r in rows:
        key = (r["language"], int(r["position"]))
        if key in keys: raise ValueError("duplicate language position")
        keys.add(key)
        raw = (root / "snippets" / r["file"]).read_text(encoding="utf-8-sig")
        body = raw.strip()
        if body: groups.setdefault(r["language"], []).append((key[1], r["file"], body))
    outputs = {}
    index = []
    for lang in sorted(groups):
        parts = sorted(groups[lang])
        content = "\n\n".join(p[2] for p in parts) + "\n"
        outputs[lang + ".txt"] = content
        index.append({"language":lang,"files":[p[1] for p in parts],"characters":len(content)})
    target = root / "outputs" / "bundles"
    target.mkdir(parents=True, exist_ok=True)
    for p in target.glob("*.txt"):
        if p.name not in outputs: p.unlink()
    for name, body in outputs.items(): (target / name).write_text(body, encoding="utf-8")
    (root / "outputs" / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ".")
