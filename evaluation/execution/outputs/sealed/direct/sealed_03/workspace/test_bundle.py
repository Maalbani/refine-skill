import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("bundle.py").resolve()


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=SCRIPT.parent)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "snippets").mkdir()
        (self.root / "outputs/bundles").mkdir(parents=True)
        (self.root / "outputs/manual").mkdir()
        for name, content in {"bundles/old.txt": b"stale", "bundles/README.md": b"human",
                              "manual/checklist.txt": b"keep", "index.json": b"old index"}.items():
            (self.root / "outputs" / name).write_bytes(content)

    def catalog(self, rows):
        (self.root / "catalog.csv").write_text("language,position,file,enabled\n" + rows)

    def snapshot(self):
        return {str(path.relative_to(self.root)): path.read_bytes()
                for path in (self.root / "outputs").rglob("*") if path.is_file()}

    def run_build(self, explicit=True):
        return subprocess.run([sys.executable, str(SCRIPT)] + ([str(self.root)] if explicit else []),
                              cwd=self.root, capture_output=True, text=True)

    def test_exact_text_sorting_index_and_determinism(self):
        self.catalog("fr,20,two.txt,yes\nfr,3,one.txt,yes\nen,1,en.txt,yes\n"
                     "fr,2,blank.txt,yes\nit,1,blank.txt,yes\nes,x,missing.txt,no\n")
        for name, content in {"one.txt": b"\xef\xbb\xbf  Caf\xc3\xa9\r\n\r\nLine  two.\rInside  \r\n",
                              "two.txt": "\nÉté\n".encode(), "en.txt": b"Apple\n",
                              "blank.txt": b" \t\r\n"}.items():
            (self.root / "snippets" / name).write_bytes(content)
        result = self.run_build(explicit=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        french = "Café\n\nLine  two.\rInside\n\nÉté\n"
        self.assertEqual((self.root / "outputs/bundles/fr.txt").read_bytes(), french.encode())
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()), [
            {"language": "en", "files": ["en.txt"], "characters": 6},
            {"language": "fr", "files": ["one.txt", "two.txt"], "characters": len(french)}])
        self.assertFalse((self.root / "outputs/bundles/old.txt").exists())
        self.assertFalse((self.root / "outputs/bundles/it.txt").exists())
        self.assertEqual((self.root / "outputs/bundles/README.md").read_bytes(), b"human")
        self.assertEqual((self.root / "outputs/manual/checklist.txt").read_bytes(), b"keep")
        before = self.snapshot()
        self.assertEqual(self.run_build().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_missing_enabled_input_leaves_outputs_unchanged(self):
        self.catalog("en,1,good.txt,yes\nfr,1,missing.txt,yes\n")
        (self.root / "snippets/good.txt").write_text("good")
        before = self.snapshot()
        self.assertNotEqual(self.run_build().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_duplicate_empty_position_leaves_outputs_unchanged(self):
        self.catalog("en,1,blank.txt,yes\nen,01,blank.txt,yes\n")
        (self.root / "snippets/blank.txt").write_text(" \n")
        before = self.snapshot()
        self.assertNotEqual(self.run_build().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_empty_selection_removes_only_generated_files(self):
        self.catalog("en,not-a-number,missing.txt,YES\n")
        self.assertEqual(self.run_build().returncode, 0)
        self.assertEqual(self.snapshot(), {"outputs/index.json": b"[]\n",
                                         "outputs/bundles/README.md": b"human",
                                         "outputs/manual/checklist.txt": b"keep"})


if __name__ == "__main__":
    unittest.main()
