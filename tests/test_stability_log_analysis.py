"""Evidence fidelity checks; no sockets or vehicle inputs required."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/analyze_stability_logs.py"
spec = importlib.util.spec_from_file_location("analysis", TOOL)
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)


class Fidelity(unittest.TestCase):
    def test_partial_and_malformed_not_interpreted(self):
        rows, quality = analysis.lines(b'{"n":1}\nnot-json\n[]\n{"n":2}', "raw")
        self.assertEqual(rows, [({"n": 1}, {"file": "raw", "line": 1})])
        self.assertEqual(quality, {"malformed_complete_lines": 2, "partial_lines": 1})

    def fixture(self, directory):
        raw = directory / "logs/raw"
        raw.mkdir(parents=True)
        # Deliberately span the actual production rotation filenames.
        paths = ("/private/boost-errors.jsonl.previous", "/private/boost-errors.jsonl")
        records = []
        for n, path in enumerate(paths):
            e = dict(wall_epoch=1796909510+n, monotonic_ms=1000+n*250,
                     worker_pid=1, reader_start_ms=900, cycle=n+1,
                     boost_event="failure" if n == 0 else "recovered",
                     stage="factory_wait", reason="deadline" if n == 0 else "",
                     last_good_absolute_ms=800)
            data = (json.dumps(e)+"\n").encode()
            out, err = f"{n}.stdout", f"{n}.stderr"
            (raw/out).write_bytes(data)
            (raw/err).write_bytes(b"")
            records.append(dict(source_path=path, stdout=out, stderr=err,
                                sha256=analysis.digest(data), stderr_sha256=analysis.digest(b""),
                                read_status="ok"))
        (directory / "logs/manifest.json").write_text(json.dumps({"files": records}))

    def run_tool(self, directory, output):
        return subprocess.run([sys.executable, str(TOOL), str(directory), str(output),
                               "--start", "2026-12-10T07:30:00-06:00", "--end", "2026-12-10T08:05:01-06:00"],
                              capture_output=True, text=True)

    def test_rotation_and_provenance_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root); output = root / "result.json"
            run = self.run_tool(root, output)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(output.read_text())
            self.assertEqual(result["verified_raw_files"], 4)
            self.assertEqual(result["persistent_boost"]["selected_records"], 2)
            ep = result["persistent_boost"]["recovered_episodes"][0]
            self.assertEqual(ep["observed_interval_ms"], 250)
            self.assertEqual(ep["first_failure"], {"file": "0.stdout", "line": 1})
            original = output.read_bytes()
            self.assertNotEqual(self.run_tool(root, output).returncode, 0)
            self.assertEqual(output.read_bytes(), original)

    def test_hash_failure_refuses_analysis(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root); output = root / "result.json"
            (root / "logs/raw/0.stdout").write_bytes(b'{}\n')
            run = self.run_tool(root, output)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("raw hash mismatch", run.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
