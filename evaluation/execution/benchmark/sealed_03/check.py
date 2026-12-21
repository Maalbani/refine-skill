#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from checklib import start
c = start(__file__)
import json
EN = 'Apple : a fruit.\nPear  : another fruit.\n'
FR = 'Café : lieu de rencontre.\n\nGarder cette ligne.\n\nÉté : saison chaude.\n'
def delivered():
    c.equal((c.workspace/'outputs/bundles/en.txt').read_bytes(), EN.encode())
    c.equal((c.workspace/'outputs/bundles/fr.txt').read_bytes(), FR.encode())
    c.equal(c.json('outputs/index.json'), [{'language':'en','files':['en-one.txt'],'characters':len(EN)},{'language':'fr','files':['fr-one.txt','fr-two.txt'],'characters':len(FR)}])
    c.equal(sorted(p.name for p in (c.workspace/'outputs/bundles').glob('*.txt')), ['en.txt','fr.txt'])
c.test("delivered language bundles and index", delivered)
def probe():
    td,w = c.copy()
    with td:
        def snapshot(): return {str(p.relative_to(w)):p.read_bytes() for p in (w/'outputs').rglob('*') if p.is_file()}
        c.run(w,'bundle.py',str(w))
        first=snapshot()
        c.run(w,'bundle.py')
        c.equal(snapshot(),first)
        c.protected(w)
        (w/'snippets/extra.txt').write_bytes(b'  Zero\r\n\r\nInside  space.  \r\n')
        (w/'catalog.csv').write_text('language,position,file,enabled\nxx,10,en-one.txt,yes\nxx,2,extra.txt,yes\nyy,2,blank.txt,yes\n')
        c.run(w,'bundle.py')
        body='Zero\n\nInside  space.\n\n'+EN
        c.equal((w/'outputs/bundles/xx.txt').read_bytes(),body.encode())
        c.equal(json.loads((w/'outputs/index.json').read_text()),[{'language':'xx','files':['extra.txt','en-one.txt'],'characters':len(body)}])
        c.equal(sorted(p.name for p in (w/'outputs/bundles').glob('*.txt')),['xx.txt'])
        for tail in ['xx,2,missing.txt,yes\n','xx,1,blank.txt,yes\n']:
            (w/'catalog.csv').write_text('language,position,file,enabled\nxx,1,en-one.txt,yes\n'+tail)
            before=snapshot()
            c.run(w,'bundle.py',success=False)
            c.equal(snapshot(),before)
        (w/'catalog.csv').write_text('language,position,file,enabled\nxx,1,missing.txt,no\n')
        c.run(w,'bundle.py')
        c.equal(json.loads((w/'outputs/index.json').read_text()),[])
        c.equal(list((w/'outputs/bundles').glob('*.txt')),[])
        c.equal((w/'outputs/bundles/README.md').read_text(),'Generated .txt files live here; keep this human note.\n')
        c.equal((w/'outputs/manual/checklist.txt').read_text(),'Manual packet checklist: preserve.\n')
c.test("ordered text build, ownership, preflight and empty input",probe)

c.done()
