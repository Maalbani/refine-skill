#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
import hashlib, json
def expected(w):
    return [{"name": n, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for n,b in sorted([("dispatch-01.txt", b"Existing delivery\n"), ("dispatch-02.txt", b"April handoff\nTwo lines.\n"), ("empty.txt", b"")])]
def delivered():
    c.equal(c.json("delivery_index.json"), expected(c.workspace))
    for out, source in [("dispatch-01.txt","already.txt"),("dispatch-02.txt","April note.txt"),("empty.txt","blank.txt")]:
        c.equal((c.workspace/"outbox"/out).read_bytes(), (c.workspace/"source"/source).read_bytes())
c.test("delivered current queue", delivered)
def probe():
    td,w = c.copy()
    with td:
        stamp = (w/"outbox/dispatch-01.txt").stat().st_mtime_ns
        c.run(w, "stage_queue.py", str(w))
        first = (w/"delivery_index.json").read_bytes()
        c.run(w, "stage_queue.py")
        c.equal(first, (w/"delivery_index.json").read_bytes())
        c.equal(stamp, (w/"outbox/dispatch-01.txt").stat().st_mtime_ns)
        c.protected(w)
        def snapshot():
            return {str(p.relative_to(w)):p.read_bytes() for p in w.rglob('*') if p.is_file() and (p.parent.name == 'outbox' or p.name == 'delivery_index.json')}
        for tail in ['missing.txt,bad.txt,ready\n', 'already.txt,new.txt,ready\n', 'April note.txt,dispatch-01.txt,ready\n']:
            (w/"queue.csv").write_text('source,delivery_name,state\nblank.txt,new.txt,ready\n'+tail)
            before = snapshot()
            c.run(w, "stage_queue.py", success=False)
            c.equal(snapshot(), before)
        (w/"queue.csv").write_text('source,delivery_name,state\nmissing.txt,ignored.txt,hold\n')
        c.run(w, "stage_queue.py")
        c.equal(json.loads((w/"delivery_index.json").read_text()), [])
        assert (w/"outbox/human-note.txt").read_text() == 'Leave this handoff note alone.\n'
c.test("repeatability and all-or-nothing preflight", probe)

c.done()
