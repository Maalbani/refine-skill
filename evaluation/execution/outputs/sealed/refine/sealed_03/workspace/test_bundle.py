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
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "snippets").mkdir()
        (self.root / "outputs/bundles").mkdir(parents=True)
        (self.root / "outputs/manual").mkdir()
        (self.root / "outputs/bundles/README.md").write_bytes(b"Human note\r\n")
        (self.root / "outputs/bundles/stale.txt").write_text("old")
        (self.root / "outputs/manual/keep.txt").write_text("manual")
        (self.root / "outputs/index.json").write_text("old index")
        (self.root / "snippets/a.txt").write_bytes(b"\xef\xbb\xbf \r\nCaf\xc3\xa9  : x\r\n\r\nKeep\rinterior. \r\n")
        (self.root / "snippets/b.txt").write_text("\nSecond.\n")
        (self.root / "snippets/blank.txt").write_text(" \n\t")

    def catalog(self, rows):
        with (self.root / "catalog.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["language", "position", "file", "enabled"])
            writer.writerows(rows)

    def outputs(self):
        return {str(path.relative_to(self.root)): path.read_bytes()
                for path in (self.root / "outputs").rglob("*") if path.is_file()}

    def test_order_text_counts_stale_and_idempotence(self):
        self.catalog([("fr", 20, "b.txt", "yes"), ("fr", 3, "a.txt", "yes"),
                      ("it", 1, "blank.txt", "yes"), ("es", "bad", "missing", "no"),
                      ("en", 1, "b.txt", "yes"), ("other", 1, "missing", "YES")])
        build(self.root)
        expected = "Café  : x\n\nKeep\rinterior.\n\nSecond.\n"
        self.assertEqual((self.root / "outputs/bundles/fr.txt").read_bytes(), expected.encode())
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [
            {"language": "en", "files": ["b.txt"], "characters": len("Second.\n")},
            {"language": "fr", "files": ["a.txt", "b.txt"], "characters": len(expected)}])
        self.assertFalse((self.root / "outputs/bundles/stale.txt").exists())
        self.assertFalse((self.root / "outputs/bundles/it.txt").exists())
        self.assertEqual((self.root / "outputs/bundles/README.md").read_bytes(), b"Human note\r\n")
        self.assertEqual((self.root / "outputs/manual/keep.txt").read_text(), "manual")
        previous = self.outputs()
        build(self.root)
        self.assertEqual(self.outputs(), previous)

    def test_empty_selection_removes_generated_only(self):
        self.catalog([])
        build(self.root)
        self.assertEqual(set(self.outputs()), {"outputs/index.json", "outputs/bundles/README.md",
                                               "outputs/manual/keep.txt"})
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [])

    def test_errors_do_not_change_outputs(self):
        script = Path(__file__).with_name("bundle.py")
        for rows in [
            [("fr", 1, "a.txt", "yes"), ("fr", 2, "missing", "yes")],
            [("fr", 1, "a.txt", "yes"), ("fr", "01", "blank.txt", "yes")],
            [("fr", 1, "blank.txt", "yes"), ("fr", 1, "blank.txt", "yes")],
        ]:
            with self.subTest(rows=rows):
                self.catalog(rows)
                original = self.outputs()
                result = subprocess.run([sys.executable, "-B", str(script), str(self.root)],
                                        capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(original, self.outputs())

    def test_cli_defaults_to_current_directory(self):
        self.catalog([("en", 1, "b.txt", "yes")])
        subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("bundle.py"))],
                       cwd=self.root, check=True, capture_output=True)
        self.assertEqual((self.root / "outputs/bundles/en.txt").read_bytes(), b"Second.\n")


if __name__ == "__main__":
    unittest.main()
