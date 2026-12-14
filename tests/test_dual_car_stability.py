import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('audit',Path(__file__).resolve().parents[1]/'tools/analyze_dual_car_stability.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

class EvidenceTests(unittest.TestCase):
 def event(self,**changes):
  d=dict(worker_exit=True,pid=42,starts=1,reason='RPM stale',wall_epoch=1797008019,
         monotonic_ms=1000,frames=10,cleanup_proven=True,term_signal=None)
  d.update(changes);return d
 def test_overlap_keeps_both_provenances(self):
  rows=[(self.event(),dict(file='detail',line=1)),(self.event(monotonic_ms=1002),dict(file='critical',line=2))]
  x=audit.merge_exits(29,rows);self.assertEqual(len(x),1);self.assertEqual(len(x[0]['provenance']),2)
 def test_worker_starts_are_distinct(self):
  x=audit.merge_exits(29,[(self.event(),{}),(self.event(starts=2),{})]);self.assertEqual(len(x),2)
 def test_generations_do_not_merge_reused_pids(self):
  x=audit.merge_exits(29,[(self.event(),{})])+audit.merge_exits(30,[(self.event(),{})]);self.assertEqual([e['generation'] for e in x],[29,30])
 def test_conflicting_cleanup_is_rejected(self):
  with self.assertRaisesRegex(ValueError,'conflicting'):audit.merge_exits(29,[(self.event(),{}),(self.event(cleanup_proven=False),{})])
 def test_conflicting_reason_is_rejected(self):
  with self.assertRaisesRegex(ValueError,'conflicting'):audit.merge_exits(29,[(self.event(),{}),(self.event(reason='signal'),{})])
 def test_partial_and_invalid_lines_are_not_events(self):
  rows,errors=audit.records(b'{"worker_exit":false}\n[]\nnot json\n{"partial":1}', 'sample')
  self.assertEqual(len(rows),1);self.assertEqual(len(errors),3);self.assertEqual(errors[-1]['error'],'incomplete final line')
 def test_terminal_overlap_is_one_exit(self):
  event=dict(resident_terminal=True,pid=42,monotonic_ms=1000,fault='factory transport closed',cleanup_proven=True)
  x=audit.merge_terminals(30,[(event,{'file':'detail'}),(dict(event,monotonic_ms=1001),{'file':'critical'})])
  self.assertEqual(len(x),1);self.assertEqual(len(x[0]['provenance']),2)
 def test_conflicting_terminal_is_rejected(self):
  event=dict(resident_terminal=True,pid=42,monotonic_ms=1000,fault='factory transport closed',cleanup_proven=True)
  with self.assertRaisesRegex(ValueError,'conflicting'):audit.merge_terminals(30,[(event,{}),(dict(event,cleanup_proven=False),{})])
if __name__=='__main__':unittest.main()
