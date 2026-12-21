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
            raise ValueError(f"Unknown shipment status: {status!r}")
        sku = row.get("sku", "").strip()
        quantity = row.get("quantity", "").strip()
        if not sku:
            raise ValueError("Active shipment rows need a nonempty SKU")
        if not quantity or not quantity.isascii() or not quantity.isdigit():
            raise ValueError(f"Quantity must contain only ASCII digits: {quantity!r}")
        units = int(quantity)
        if units <= 0:
            raise ValueError("Quantity must be positive")
        totals[sku] = totals.get(sku, 0) + (units if status == "shipped" else -units)
    return [{"sku": sku, "net_units": totals[sku]} for sku in sorted(totals)]

if __name__ == "__main__":
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        result = summarize(csv.DictReader(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"schema_version": SCHEMA_VERSION, "items": result}, f, indent=2)
