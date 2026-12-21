import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

class Checks:
    def __init__(self, task):
        self.task = Path(task).resolve().parent
        self.workspace = Path(sys.argv[1]).resolve()
        self.results = []
    def test(self, name, fn):
        try:
            fn()
            self.results.append(dict(name=name, passed=True, detail="ok"))
        except Exception as e:
            self.results.append(dict(name=name, passed=False, detail=str(e)[:600]))
    def equal(self, actual, expected):
        if actual != expected:
            raise AssertionError("expected " + repr(expected) + "; got " + repr(actual))
    def protected(self, root=None):
        root = self.workspace if root is None else root
        snapshot = json.loads((self.task / "protected.json").read_text())
        for name, digest in snapshot.items():
            p = root / name
            assert p.is_file(), "missing protected input: " + name
            assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, "changed protected input: " + name
    def json(self, name):
        return json.loads((self.workspace / name).read_text(encoding="utf-8"))
    def run(self, root, *args, success=True):
        result = subprocess.run([sys.executable, *args], cwd=root, text=True, capture_output=True,
            timeout=15, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        assert (result.returncode == 0) == success, ("unexpected exit " + str(result.returncode) + ": " + result.stderr[-500:])
        return result
    def copy(self):
        td = tempfile.TemporaryDirectory(prefix="synthetic_benchmark_")
        dest = Path(td.name) / "workspace"
        shutil.copytree(self.workspace, dest)
        return td, dest
    def done(self):
        print(json.dumps(dict(passed=all(r["passed"] for r in self.results), checks=self.results)))

def start(task):
    c = Checks(task)
    c.test("source data and existing scope preserved", c.protected)
    return c
