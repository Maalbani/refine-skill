#!/usr/bin/env python3
"""Recheck archived solver workspaces, or reference solutions, without an LLM."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', action='store_true', help='check six reference solutions')
    parser.add_argument('--method', help='optional archived method filter')
    parser.add_argument('--split', choices=['development', 'sealed'])
    args = parser.parse_args()
    suite = json.loads((ROOT / 'benchmark/suite.json').read_text())
    rows = []
    for task in suite['tasks']:
        if args.split and args.split != task['split']:
            continue
        if args.reference:
            targets = [('reference', ROOT / 'benchmark' / task['id'] / 'reference_solution')]
        else:
            targets = [(p.name, p / task['id'] / 'workspace')
                       for p in sorted((ROOT / 'outputs' / task['split']).iterdir())
                       if p.is_dir() and (not args.method or p.name == args.method)]
        for method, workspace in targets:
            if not workspace.is_dir():
                continue
            check = ROOT / 'benchmark' / task['check']
            proc = subprocess.run([sys.executable, '-B', str(check), str(workspace)],
                                  capture_output=True, text=True, timeout=90)
            try:
                outcome = json.loads(proc.stdout)
            except ValueError:
                outcome = {'passed': False, 'checks': [], 'error': proc.stderr[-1000:]}
            rows.append({'task': task['id'], 'method': method, **outcome})
    print(json.dumps({'passed': sum(row['passed'] for row in rows),
                      'total': len(rows), 'results': rows}, indent=2))
    return 0 if rows and all(row['passed'] for row in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
