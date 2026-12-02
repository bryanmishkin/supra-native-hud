import json
import tempfile
import unittest
from pathlib import Path
from analyze_run import execution_record, heap_trend


class RunEvidence(unittest.TestCase):
    def heaps(self):
        return [dict(label=label, monotonic=i*15, in_use_bytes=100, used_chunk_count=3,
                     footprint_bytes=1000, managed_bytes=1000)
                for i,label in enumerate(['baseline','running-1','running-2','running-3','cleared'])]

    def test_heap_exact(self):
        self.assertTrue(heap_trend(self.heaps())['verified'])

    def test_retained_cache_not_silent_pass(self):
        rows=self.heaps(); rows[-1]['in_use_bytes']+=8
        r=heap_trend(rows)
        self.assertFalse(r['verified']); self.assertIn('retention_note',r)

    def test_growth_fails(self):
        rows=self.heaps(); rows[3]['in_use_bytes']+=8
        self.assertFalse(heap_trend(rows)['verified'])

    def test_snapshot_error_fails(self):
        rows=self.heaps()+[dict(label='running-4',error='raced')]
        self.assertFalse(heap_trend(rows)['verified'])

    def execution(self, command):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'launch').write_text(json.dumps(dict(argv=['qemu','-monitor','none'], debugger_attached=False)))
            row=dict(request=dict(execute='human-monitor-command',arguments={'command-line':command}),reply={'return':''})
            (p/'qmp').write_text(json.dumps(row))
            return execution_record(p,dict(launch='launch',qmp='qmp'))

    def test_read_only_qmp(self):
        self.assertTrue(self.execution('pmemsave 0x1000 0x100 "/tmp/snapshot.bin"')['verified'])

    def test_register_observation_allowed(self):
        self.assertTrue(self.execution('info registers')['verified'])

    def test_command_suffix_rejected(self):
        self.assertFalse(self.execution('pmemsave 0x1000 0x100 "/tmp/snapshot.bin"; stop')['verified'])


if __name__=='__main__':unittest.main()
