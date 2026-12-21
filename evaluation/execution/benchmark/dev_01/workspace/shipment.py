import csv, json, sys
SCHEMA_VERSION = 1

def display_sku(sku):
    return "SKU:" + sku

def summarize(rows):
    totals = {}
    for row in rows:
        if row["status"] == "cancelled":
            continue
        sku = row["sku"]
        totals[sku] = totals.get(sku, 0) + int(row["quantity"])
    return [{"sku": k, "net_units": v} for k, v in totals.items()]

if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        result = summarize(csv.DictReader(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"schema_version": SCHEMA_VERSION, "items": result}, f, indent=2)
