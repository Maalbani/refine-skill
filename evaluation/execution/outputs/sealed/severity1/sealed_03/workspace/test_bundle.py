import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


BUILDER = Path(__file__).with_name("bundle.py").resolve()


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "snippets").mkdir()
        (self.root / "outputs/bundles").mkdir(parents=True)
        (self.root / "outputs/manual").mkdir()
        (self.root / "outputs/bundles/README.md").write_text("Human note\n")
        (self.root / "outputs/bundles/old.txt").write_text("Stale\n")
        (self.root / "outputs/manual/checklist.txt").write_text("Manual\n")
        (self.root / "outputs/index.json").write_text('["old"]\n')

    def catalog(self, rows):
        (self.root / "catalog.csv").write_text(
            "language,position,file,enabled\n" + rows, encoding="utf-8")

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes()
                for p in (self.root / "outputs").rglob("*") if p.is_file()}

    def run_builder(self, explicit=True):
        command = [sys.executable, "-B", str(BUILDER)]
        if explicit:
            command.append(str(self.root))
        return subprocess.run(command, cwd=self.root, capture_output=True, text=True)

    def test_unicode_interior_order_index_and_preservation(self):
        self.catalog("fr,20,b.txt,yes\nfr,3,a.txt,yes\nit,1,empty.txt,yes\n"
                     "es,garbage,missing.txt,no\nfr,3,missing.txt,Yes\n")
        (self.root / "snippets/a.txt").write_bytes(
            "\ufeff  Café  : un\r\n\r\n  gardé\tici  \r\n".encode("utf-8"))
        (self.root / "snippets/b.txt").write_text("  Été\n", encoding="utf-8")
        (self.root / "snippets/empty.txt").write_text(" \n\t")
        run = self.run_builder()
        self.assertEqual(run.returncode, 0, run.stderr)
        body = "Café  : un\n\n  gardé\tici\n\nÉté\n"
        self.assertEqual((self.root / "outputs/bundles/fr.txt").read_bytes(),
                         body.encode("utf-8"))
        self.assertEqual(json.loads((self.root / "outputs/index.json").read_text()),
                         [dict(language="fr", files=["a.txt", "b.txt"],
                               characters=len(body))])
        self.assertFalse((self.root / "outputs/bundles/old.txt").exists())
        self.assertFalse((self.root / "outputs/bundles/it.txt").exists())
        self.assertEqual((self.root / "outputs/bundles/README.md").read_text(), "Human note\n")
        self.assertEqual((self.root / "outputs/manual/checklist.txt").read_text(), "Manual\n")
        before = self.snapshot()
        self.assertEqual(self.run_builder(False).returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_missing_enabled_file_keeps_outputs_unchanged(self):
        self.catalog("en,1,a.txt,yes\nfr,1,missing.txt,yes\n")
        (self.root / "snippets/a.txt").write_text("Valid\n")
        before = self.snapshot()
        self.assertNotEqual(self.run_builder().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_duplicate_empty_position_keeps_outputs_unchanged(self):
        self.catalog("en,1,empty.txt,yes\nen,01,empty.txt,yes\n")
        (self.root / "snippets/empty.txt").write_text(" \n")
        before = self.snapshot()
        self.assertNotEqual(self.run_builder().returncode, 0)
        self.assertEqual(self.snapshot(), before)

    def test_empty_selection_cleans_generated_only(self):
        self.catalog("en,nonsense,missing.txt,no\n")
        self.assertEqual(self.run_builder().returncode, 0)
        self.assertEqual(self.snapshot(), {
            "outputs/bundles/README.md": b"Human note\n",
            "outputs/manual/checklist.txt": b"Manual\n",
            "outputs/index.json": b"[]\n"})

    def test_languages_sorted_and_positions_independent(self):
        self.catalog("fr,1,a.txt,yes\nen,1,a.txt,yes\n")
        (self.root / "snippets/a.txt").write_text("Body\n")
        self.assertEqual(self.run_builder().returncode, 0)
        index = json.loads((self.root / "outputs/index.json").read_text())
        self.assertEqual([row["language"] for row in index], ["en", "fr"])


if __name__ == "__main__":
    unittest.main()
