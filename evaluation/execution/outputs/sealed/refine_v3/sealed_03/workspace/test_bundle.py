import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from bundle import build

SCRIPT = Path(__file__).with_name("bundle.py").resolve()


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "snippets").mkdir()
        (self.root / "outputs/bundles").mkdir(parents=True)
        (self.root / "outputs/manual").mkdir()
        (self.root / "outputs/bundles/README.md").write_bytes(b"human\r\nnote")
        (self.root / "outputs/manual/checklist.txt").write_text("manual")
        (self.root / "outputs/bundles/old.txt").write_text("old")
        (self.root / "outputs/index.json").write_text("old index")

    def catalog(self, rows):
        with (self.root / "catalog.csv").open("w", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(["language", "position", "file", "enabled"])
            writer.writerows(rows)

    def outputs(self):
        return {str(path.relative_to(self.root)): path.read_bytes()
                for path in (self.root / "outputs").rglob("*") if path.is_file()}

    def test_exact_content_index_cleanup_and_repeat(self):
        (self.root / "snippets/first").write_bytes("\ufeff \r\nCafé  x\r\n\r\nkeep\rinterior\t \r\n".encode())
        (self.root / "snippets/second").write_text("\nété\n")
        (self.root / "snippets/blank").write_text("\t \n")
        self.catalog([["fr", 20, "second", "yes"], ["fr", 3, "first", "yes"],
                      ["it", 1, "blank", "yes"], ["es", "bad", "missing", "no"],
                      ["de", 1, "missing", "YES"]])
        build(self.root)
        expected = "Café  x\n\nkeep\rinterior\n\nété\n"
        self.assertEqual((self.root / "outputs/bundles/fr.txt").read_bytes(), expected.encode())
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()),
                         [{"language": "fr", "files": ["first", "second"], "characters": len(expected)}])
        self.assertFalse((self.root / "outputs/bundles/it.txt").exists())
        self.assertFalse((self.root / "outputs/bundles/old.txt").exists())
        self.assertEqual((self.root / "outputs/bundles/README.md").read_bytes(), b"human\r\nnote")
        self.assertEqual((self.root / "outputs/manual/checklist.txt").read_text(), "manual")
        before = self.outputs()
        subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root, check=True)
        self.assertEqual(self.outputs(), before)

    def test_missing_enabled_file_leaves_all_outputs_unchanged(self):
        (self.root / "snippets/valid").write_text("valid")
        self.catalog([["a", 1, "valid", "yes"], ["z", 1, "missing", "yes"]])
        before = self.outputs()
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root)], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.outputs(), before)

    def test_duplicate_even_for_empty_snippet_leaves_outputs_unchanged(self):
        (self.root / "snippets/blank").write_text(" \n")
        self.catalog([["fr", "01", "blank", "yes"], ["fr", "1", "blank", "yes"]])
        before = self.outputs()
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root)], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.outputs(), before)

    def test_empty_selection_removes_generated_only(self):
        self.catalog([["es", 1, "missing", "no"]])
        build(self.root)
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [])
        self.assertFalse(list((self.root / "outputs/bundles").glob("*.txt")))
        self.assertEqual((self.root / "outputs/manual/checklist.txt").read_text(), "manual")


if __name__ == "__main__":
    unittest.main()
