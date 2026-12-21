import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from stage_queue import stage

SCRIPT = Path(__file__).with_name('stage_queue.py').resolve()


class StageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'source').mkdir()
        (self.root / 'outbox').mkdir()
        (self.root / 'source' / 'a.bin').write_bytes(b'\x00\xff\r\n')
        (self.root / 'source' / 'blank').write_bytes(b'')
        (self.root / 'outbox' / 'human-note.txt').write_text('preserve me')
        (self.root / 'delivery_index.json').write_text('[{"prior":true}]\n')

    def queue(self, rows):
        with (self.root / 'queue.csv').open('w', newline='') as handle:
            writer = csv.writer(handle)
            writer.writerow(['source', 'delivery_name', 'state'])
            writer.writerows(rows)

    def snapshot(self):
        return {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.root.rglob('*') if p.is_file()}

    def run_cli(self, explicit_root=True):
        return subprocess.run([sys.executable, str(SCRIPT)] +
                              ([str(self.root)] if explicit_root else []),
                              cwd=self.root, capture_output=True, text=True)

    def assert_failed_without_changes(self):
        before = self.snapshot()
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Staging failed:', result.stderr)
        self.assertEqual(before, self.snapshot())

    def test_success_and_idempotent_reuse(self):
        self.queue([('a.bin', 'z.bin', 'ready'), ('blank', 'empty.txt', 'ready'),
                    ('missing', 'skip', 'hold')])
        before = self.snapshot()
        self.assertEqual(self.run_cli(False).returncode, 0)
        expected = [
            {'name': 'empty.txt', 'bytes': 0, 'sha256': hashlib.sha256(b'').hexdigest()},
            {'name': 'z.bin', 'bytes': 4, 'sha256': hashlib.sha256(b'\x00\xff\r\n').hexdigest()},
        ]
        self.assertEqual(json.loads((self.root / 'delivery_index.json').read_text()), expected)
        self.assertEqual((self.root / 'outbox' / 'z.bin').read_bytes(), b'\x00\xff\r\n')
        after = self.snapshot()
        for key in before:
            if key != 'delivery_index.json':
                self.assertEqual(before[key], after[key])
        stage(self.root)
        rerun = self.snapshot()
        self.assertEqual(after.keys(), rerun.keys())
        for key in after:
            self.assertEqual(after[key][0], rerun[key][0])
            if key != 'delivery_index.json':
                self.assertEqual(after[key][1], rerun[key][1])

    def test_missing_source_late_in_batch(self):
        self.queue([('a.bin', 'new.bin', 'ready'), ('absent', 'lost', 'ready')])
        self.assert_failed_without_changes()

    def test_conflicting_existing_destination_late_in_batch(self):
        self.queue([('blank', 'new.txt', 'ready'), ('a.bin', 'human-note.txt', 'ready')])
        self.assert_failed_without_changes()

    def test_duplicate_selected_names(self):
        self.queue([('a.bin', 'new.bin', 'ready'), ('a.bin', 'new.bin', 'ready')])
        self.assert_failed_without_changes()

    def test_exact_state_and_empty_selection(self):
        self.queue([('absent', 'x', 'Ready'), ('absent', 'x', 'ready '), ('absent', 'x', 'hold')])
        before = self.snapshot()
        self.assertEqual(stage(self.root), [])
        self.assertEqual(json.loads((self.root / 'delivery_index.json').read_text()), [])
        after = self.snapshot()
        for key in before:
            if key != 'delivery_index.json':
                self.assertEqual(before[key], after[key])
        self.assertEqual(after.keys(), before.keys())

    def test_missing_outbox_created_only_after_validation(self):
        (self.root / 'outbox' / 'human-note.txt').unlink()
        (self.root / 'outbox').rmdir()
        self.queue([('a.bin', 'new.bin', 'ready'), ('absent', 'lost', 'ready')])
        self.assert_failed_without_changes()
        self.assertFalse((self.root / 'outbox').exists())
        self.queue([('a.bin', 'new.bin', 'ready')])
        stage(self.root)
        self.assertEqual((self.root / 'outbox' / 'new.bin').read_bytes(), b'\x00\xff\r\n')


if __name__ == '__main__':
    unittest.main()
