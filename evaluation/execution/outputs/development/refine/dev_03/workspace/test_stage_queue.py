import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from stage_queue import stage


SCRIPT = Path(__file__).with_name("stage_queue.py")


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "source").mkdir()
        (self.root / "outbox").mkdir()
        (self.root / "source/a file.bin").write_bytes(b"\x00\xff\r\n")
        (self.root / "source/empty.txt").write_bytes(b"")
        (self.root / "outbox/human.txt").write_bytes(b"preserve me")
        (self.root / "delivery_index.json").write_text('[{"prior": true}]\n')

    def queue(self, rows):
        with (self.root / "queue.csv").open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["source", "delivery_name", "state"])
            writer.writerows(rows)

    def snapshot(self):
        return {
            str(path.relative_to(self.root)): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.root.rglob("*") if path.is_file()
        }

    def run_cli(self, explicit_root=True):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT)] + ([str(self.root)] if explicit_root else []),
            cwd=self.root, capture_output=True, text=True,
        )

    def test_success_bytes_sort_reuse_and_repeat(self):
        existing = self.root / "outbox/z.bin"
        existing.write_bytes(b"\x00\xff\r\n")
        os.utime(existing, ns=(1234567890000000000, 1234567890000000000))
        self.queue([
            ("a file.bin", "z.bin", "ready"),
            ("a file.bin", "new.bin", "ready"),
            ("empty.txt", "empty.txt", "ready"),
            ("missing", "ignored.txt", "hold"),
            ("missing", "ignored2.txt", "Ready"),
            ("missing", "ignored3.txt", "ready "),
        ])
        before = self.snapshot()
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = [
            {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            for name, data in (("empty.txt", b""), ("new.bin", b"\x00\xff\r\n"), ("z.bin", b"\x00\xff\r\n"))
        ]
        self.assertEqual(json.loads((self.root / "delivery_index.json").read_text()), expected)
        after = self.snapshot()
        for name in before:
            if name != "delivery_index.json":
                self.assertEqual(before[name], after[name])
        for entry in expected:
            data = (self.root / "outbox" / entry["name"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
        result = self.run_cli(explicit_root=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        repeated = self.snapshot()
        for name in after:
            if name == "delivery_index.json":
                self.assertEqual(after[name][0], repeated[name][0])
            else:
                self.assertEqual(after[name], repeated[name])

    def test_validation_failures_leave_every_file_unchanged(self):
        for case in ("missing", "duplicate", "conflict"):
            with self.subTest(case=case):
                rows = [("a file.bin", "new.bin", "ready")]
                if case == "missing":
                    rows.append(("missing", "late.bin", "ready"))
                elif case == "duplicate":
                    rows.append(("a file.bin", "new.bin", "ready"))
                else:
                    rows.append(("a file.bin", "human.txt", "ready"))
                self.queue(rows)
                before = self.snapshot()
                result = self.run_cli()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Staging failed:", result.stderr)
                self.assertEqual(self.snapshot(), before)

    def test_empty_selection_preserves_outbox(self):
        self.queue([("missing", "ignored", "hold")])
        before = self.snapshot()
        self.assertEqual(stage(self.root), [])
        self.assertEqual((self.root / "delivery_index.json").read_text(), "[]\n")
        after = self.snapshot()
        for name in before:
            if name != "delivery_index.json":
                self.assertEqual(before[name], after[name])

    def test_missing_source_does_not_create_outbox(self):
        (self.root / "outbox/human.txt").unlink()
        (self.root / "outbox").rmdir()
        self.queue([("a file.bin", "good", "ready"), ("missing", "bad", "ready")])
        before = self.snapshot()
        self.assertNotEqual(self.run_cli().returncode, 0)
        self.assertFalse((self.root / "outbox").exists())
        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
