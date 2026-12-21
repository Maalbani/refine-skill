import csv, json, sys
SCHEMA_VERSION = 1

def display_sku(sku):
    return "SKU:" + sku

def summarize(rows):
    totals = {}
    for row in rows:
        status = row.get("status", "").strip().lower()
        if status == "cancelled":
            continue
        if status not in ("shipped", "returned"):
            raise ValueError("Unknown shipment status: " + status)
        sku = row.get("sku", "").strip()
        quantity = row.get("quantity", "").strip()
        if not sku:
            raise ValueError("Active rows require a nonempty SKU")
        if not quantity or any(c not in "0123456789" for c in quantity):
            raise ValueError("Quantity must contain only ASCII digits")
        units = int(quantity)
        if units <= 0:
            raise ValueError("Quantity must be positive")
        totals[sku] = totals.get(sku, 0) + (units if status == "shipped" else -units)
    return [{"sku": k, "net_units": totals[k]} for k in sorted(totals)]

if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        result = summarize(csv.DictReader(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"schema_version": SCHEMA_VERSION, "items": result}, f, indent=2)
