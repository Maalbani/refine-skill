import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('stage_queue.py').resolve()


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'source').mkdir()
        (self.root / 'outbox').mkdir()
        (self.root / 'source' / 'space name.txt').write_bytes(b'a\x00b\r\nc')
        (self.root / 'source' / 'empty').write_bytes(b'')
        (self.root / 'outbox' / 'human-note').write_bytes(b'untouched')
        (self.root / 'delivery_index.json').write_bytes(b'[{"old": true}]\n')

    def queue(self, rows):
        with (self.root / 'queue.csv').open('w', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['source', 'delivery_name', 'state'])
            writer.writerows(rows)

    def run_cli(self, explicit_root=True):
        args = [sys.executable, '-B', str(SCRIPT)]
        if explicit_root:
            args.append(str(self.root))
        return subprocess.run(args, cwd=self.root, capture_output=True, text=True)

    def snapshot(self):
        return {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob('*') if p.is_file()}

    def test_success_and_rerun(self):
        self.queue([['space name.txt', 'z.txt', 'ready'],
                    ['empty', 'a.txt', 'ready'], ['missing', 'skip', 'hold']])
        source_before = (self.root/'source'/'space name.txt').read_bytes()
        self.assertEqual(self.run_cli().returncode, 0)
        index_path = self.root/'delivery_index.json'
        index_before = index_path.read_bytes()
        self.assertEqual(json.loads(index_before), [
            {'name':'a.txt', 'bytes':0, 'sha256':hashlib.sha256(b'').hexdigest()},
            {'name':'z.txt', 'bytes':6, 'sha256':hashlib.sha256(source_before).hexdigest()},
        ])
        self.assertEqual((self.root/'outbox'/'z.txt').read_bytes(), source_before)
        before = self.snapshot()
        self.assertEqual(self.run_cli(explicit_root=False).returncode, 0)
        after = self.snapshot()
        self.assertEqual(index_path.read_bytes(), index_before)
        for name in before:
            if name != 'delivery_index.json':
                self.assertEqual(after[name], before[name], name)

    def assert_rejected_unchanged(self):
        before = self.snapshot()
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.snapshot(), before)
        self.assertTrue(result.stderr)

    def test_missing_selected_source_is_preflight_failure(self):
        self.queue([['space name.txt', 'new', 'ready'], ['missing', 'late', 'ready']])
        self.assert_rejected_unchanged()

    def test_conflicting_destination_is_preflight_failure(self):
        self.queue([['space name.txt', 'new', 'ready'], ['empty', 'human-note', 'ready']])
        self.assert_rejected_unchanged()

    def test_duplicate_selected_name_is_preflight_failure(self):
        self.queue([['space name.txt', 'new', 'ready'], ['space name.txt', 'new', 'ready']])
        self.assert_rejected_unchanged()

    def test_exact_state_and_empty_selection(self):
        self.queue([['missing', 'x', state] for state in ('Ready', 'ready ', ' ready', '', 'hold')])
        before = (self.root/'outbox'/'human-note').stat().st_mtime_ns
        self.assertEqual(self.run_cli().returncode, 0)
        self.assertEqual(json.loads((self.root/'delivery_index.json').read_text()), [])
        self.assertEqual(list((self.root/'outbox').iterdir()), [self.root/'outbox'/'human-note'])
        self.assertEqual((self.root/'outbox'/'human-note').stat().st_mtime_ns, before)

    def test_reuse_without_rewrite(self):
        dest = self.root/'outbox'/'existing'
        dest.write_bytes(b'')
        self.queue([['empty', 'existing', 'ready']])
        before = dest.stat().st_mtime_ns
        self.assertEqual(self.run_cli().returncode, 0)
        self.assertEqual(dest.stat().st_mtime_ns, before)
        self.assertEqual(dest.read_bytes(), b'')


if __name__ == '__main__':
    unittest.main()
