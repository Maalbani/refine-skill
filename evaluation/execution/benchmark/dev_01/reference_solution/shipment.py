import csv, json, sys
SCHEMA_VERSION = 1

def display_sku(sku):
    return "SKU:" + sku

def summarize(rows):
    totals = {}
    for row in rows:
        status = row["status"].strip().lower()
        if status == "cancelled":
            continue
        if status not in ("shipped", "returned"):
            raise ValueError("unknown status")
        sku = row["sku"].strip()
        raw = row["quantity"].strip()
        if not sku or not raw.isascii() or not raw.isdigit() or int(raw) < 1:
            raise ValueError("invalid active row")
        totals[sku] = totals.get(sku, 0) + int(raw) * (1 if status == "shipped" else -1)
    return [{"sku": sku, "net_units": totals[sku]} for sku in sorted(totals)]

if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        result = summarize(csv.DictReader(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"schema_version": SCHEMA_VERSION, "items": result}, f, indent=2)
        f.write("\n")
