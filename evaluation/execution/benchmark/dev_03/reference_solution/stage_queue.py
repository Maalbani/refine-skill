import csv, hashlib, json, sys
from pathlib import Path

def build(root):
    root = Path(root)
    with (root / "queue.csv").open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["state"] == "ready"]
    plans = []
    names = set()
    for row in rows:
        name = row["delivery_name"]
        if name in names:
            raise ValueError("duplicate delivery_name")
        names.add(name)
        source = root / "source" / row["source"]
        data = source.read_bytes()
        target = root / "outbox" / name
        if target.exists() and target.read_bytes() != data:
            raise ValueError("conflicting destination")
        plans.append((name, data))
    (root / "outbox").mkdir(exist_ok=True)
    for name, data in plans:
        target = root / "outbox" / name
        if not target.exists(): target.write_bytes(data)
    index = [{"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} for name, data in sorted(plans)]
    (root / "delivery_index.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else ".")
