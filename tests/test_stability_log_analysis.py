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

    def test_critical_coverage_stays_separate_from_rotated_detail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); self.fixture(root)
            manifest_path = root / "logs/manifest.json"
            manifest = json.loads(manifest_path.read_text())
            epoch = 1796909510
            first = dict(worker_exit=True, starts=1, wall_epoch=epoch,
                         reason="RPM stale", frames=10, cleanup_proven=True)
            second = dict(first, starts=2, reason="rpm_transport:factory feed stale")
            snapshot = dict(rpm_exit_state=True, wall_epoch=epoch,
                            reason=second["reason"], stage="source_read",
                            snapshot_ms=1357, frame_sample_ms=1000,
                            latest_sample_ms=1353, latest_sample_valid=True)
            contents = {
                ".start.json": [dict(generation=26, wall_epoch=epoch)],
                ".previous.jsonl": [], ".jsonl": [second],
                ".critical.previous.jsonl": [],
                ".critical.jsonl": [first, snapshot, second]}
            for suffix, values in contents.items():
                n = len(manifest["files"])
                data = b"".join((json.dumps(v)+"\n").encode() for v in values)
                out, err = f"{n}.stdout", f"{n}.stderr"
                (root / "logs/raw" / out).write_bytes(data)
                (root / "logs/raw" / err).write_bytes(b"")
                manifest["files"].append(dict(
                    source_path="/private/trips-v22/trip-10"+suffix,
                    stdout=out, stderr=err, sha256=analysis.digest(data),
                    stderr_sha256=analysis.digest(b""), read_status="ok"))
            manifest_path.write_text(json.dumps(manifest))
            output = root / "result.json"
            run = self.run_tool(root, output)
            self.assertEqual(run.returncode, 0, run.stderr)
            trip = json.loads(output.read_text())["trips"][0]
            self.assertEqual(sum(trip["exit_reasons_selected_window"].values()), 1)
            critical = trip["critical"]
            self.assertEqual(critical["worker_exit_sequence"], [1, 2])
            self.assertEqual(sum(critical["exit_reasons_selected_window"].values()), 2)
            self.assertEqual(critical["rpm_exit_snapshots"][0]["latest_sample_ms"], 1353)
            self.assertEqual(trip["selected_exits"][0]["rpm_exit_class"],
                             "source_reader_deadline_rejected")


if __name__ == "__main__":
    unittest.main()
