import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import build


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "snippets").mkdir()
        (self.root / "outputs/bundles").mkdir(parents=True)
        (self.root / "outputs/manual").mkdir()
        (self.root / "outputs/bundles/old.txt").write_bytes(b"old\n")
        (self.root / "outputs/bundles/README.md").write_bytes(b"human\n")
        (self.root / "outputs/manual/checklist.txt").write_bytes(b"manual\n")
        (self.root / "outputs/index.json").write_bytes(b"old index\n")

    def catalog(self, rows):
        with (self.root / "catalog.csv").open("w", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(["language", "position", "file", "enabled"])
            writer.writerows(rows)

    def outputs(self):
        return {str(p.relative_to(self.root)): p.read_bytes()
                for p in (self.root / "outputs").rglob("*") if p.is_file()}

    def assert_human_preserved(self):
        self.assertEqual((self.root / "outputs/bundles/README.md").read_bytes(), b"human\n")
        self.assertEqual((self.root / "outputs/manual/checklist.txt").read_bytes(), b"manual\n")

    def test_exact_content_index_order_and_determinism(self):
        (self.root / "snippets/first").write_bytes("\ufeff  Café\r\n\r\nLine  two\rkeep\tspace  ".encode())
        (self.root / "snippets/last").write_bytes("\nÉté\n\n".encode())
        (self.root / "snippets/empty").write_bytes(b" \t\r\n")
        self.catalog([("fr", 20, "last", "yes"), ("fr", 3, "first", "yes"),
                      ("fr", 2, "empty", "yes"), ("it", 1, "empty", "yes"),
                      ("es", "invalid", "missing", "no"),
                      ("en", 1, "last", "yes"), ("pt", 1, "missing", "Yes")])
        build(self.root)
        expected = "Café\n\nLine  two\rkeep\tspace\n\nÉté\n"
        self.assertEqual((self.root / "outputs/bundles/fr.txt").read_bytes(), expected.encode())
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [
            {"language": "en", "files": ["last"], "characters": 4},
            {"language": "fr", "files": ["first", "last"], "characters": len(expected)},
        ])
        self.assertEqual(sorted(p.name for p in (self.root / "outputs/bundles").glob("*.txt")), ["en.txt", "fr.txt"])
        self.assert_human_preserved()
        before = self.outputs()
        build(self.root)
        self.assertEqual(self.outputs(), before)

    def test_missing_enabled_file_preserves_all_outputs(self):
        (self.root / "snippets/good").write_bytes(b"a")
        self.catalog([("a", 1, "good", "yes"), ("z", 2, "missing", "yes")])
        before = self.outputs()
        run = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("bundle.py")), str(self.root)], capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(self.outputs(), before)

    def test_duplicate_empty_positions_preserve_all_outputs(self):
        (self.root / "snippets/empty").write_bytes(b" \n")
        self.catalog([("fr", "03", "empty", "yes"), ("fr", "3", "empty", "yes")])
        before = self.outputs()
        run = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("bundle.py")), str(self.root)], capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(self.outputs(), before)

    def test_empty_selection_default_root(self):
        self.catalog([("es", "invalid", "missing", "no")])
        run = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("bundle.py"))], cwd=self.root, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [])
        self.assertEqual(list((self.root / "outputs/bundles").glob("*.txt")), [])
        self.assert_human_preserved()


if __name__ == "__main__":
    unittest.main()
