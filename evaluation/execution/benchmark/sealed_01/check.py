#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
c.test("delivered availability artifact", lambda: c.equal(c.json("availability.json"), {'format': 'windows-v1', 'rooms': [{'room': 'Atrium', 'windows': [[480, 660], [720, 750]], 'minutes': 210}, {'room': 'Pod', 'windows': [[60, 90]], 'minutes': 30}]}))
def behavior():
    td,w = c.copy()
    with td:
        c.run(w, "-c", r"""
from availability import merge_windows, label, FORMAT_VERSION
assert label(' A ') == 'Room  A ' and FORMAT_VERSION == 'windows-v1'
assert merge_windows(iter([])) == []
def row(a,b,room='R'): return dict(room=room,start=a,end=b,state='open')
assert merge_windows(iter([row(4,8),row(0,4),row(2,3),row(4,8),row(10,11),row(0,1440,'r'),{'state':'cancelled'}])) == [{'room':'R','windows':[[0,8],[10,11]],'minutes':9},{'room':'r','windows':[[0,1440]],'minutes':1440}]
for bad in [row(2,2),row(3,2),row(-1,2),row(0,1441),row(True,2),row(0,2.0),row(0,1,' '),dict(state='held')]:
    try: merge_windows([bad])
    except ValueError: pass
    else: raise AssertionError('accepted invalid row: '+repr(bad))
""")
        c.run(w, "availability.py", "windows.json", "probe.json")
        c.protected(w)
        import json
        c.equal(json.loads((w/"probe.json").read_text()), {'format': 'windows-v1', 'rooms': [{'room': 'Atrium', 'windows': [[480, 660], [720, 750]], 'minutes': 210}, {'room': 'Pod', 'windows': [[60, 90]], 'minutes': 30}]})
c.test("interval union and validation API", behavior)

c.done()
