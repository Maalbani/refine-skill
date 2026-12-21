#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
c.test("delivered sample artifact", lambda: c.equal(c.json("current.json"), {'schema_version': 1, 'items': [{'sku': 'A7', 'net_units': 3}, {'sku': 'B2', 'net_units': -2}, {'sku': 'C9', 'net_units': 0}]}))
def behavior():
    td, w = c.copy()
    with td:
        c.run(w, "-c", r"""
from shipment import summarize, display_sku, SCHEMA_VERSION
assert SCHEMA_VERSION == 1 and display_sku(' a ') == 'SKU: a '
assert summarize(iter([])) == []
rows = [{'sku':' x ', 'status':' SHIPPED ', 'quantity':' 003 '},
        {'sku':'x','status':'returned','quantity':'3'},
        {'sku':'X','status':'RETURNED','quantity':'4'},
        {'sku':'','status':'Cancelled','quantity':'bad'}]
assert summarize(iter(rows)) == [{'sku':'X','net_units':-4},{'sku':'x','net_units':0}]
for raw in ['0', '-1', '+2', '1.5', '', 'two', '２']:
    try: summarize([{'sku':'A','status':'shipped','quantity':raw}])
    except ValueError: pass
    else: raise AssertionError('accepted invalid quantity: ' + raw)
for row in [{'sku':' ','status':'returned','quantity':'2'}, {'sku':'A','status':'pending','quantity':'2'}]:
    try: summarize([row])
    except ValueError: pass
    else: raise AssertionError('accepted invalid row')
""")
        c.run(w, "shipment.py", "input.csv", "probe.json")
        c.protected(w)
        import json
        c.equal(json.loads((w / "probe.json").read_text()), {'schema_version': 1, 'items': [{'sku': 'A7', 'net_units': 3}, {'sku': 'B2', 'net_units': -2}, {'sku': 'C9', 'net_units': 0}]})
c.test("public API edge cases and CLI", behavior)

c.done()
