import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from summarize_trip_logs import summarize
class SummaryTests(unittest.TestCase):
 def test_partial_and_malformed_files_do_not_hide_other_sessions(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);(r/'trip-1.start.json').write_text('{"generation":1}')
   (r/'trip-2.start.json').write_text('{"generation":')
   (r/'trip-1.previous.jsonl').write_text('{"boost_event":"failure"}\nnull\n')
   original=b'{"dropped_records":2}\n{"unfinished":'
   (r/'trip-1.jsonl').write_bytes(original);m=summarize(r)
   self.assertEqual(len(m['bad_metadata']),1);self.assertEqual(len(m['sessions']),1)
   s=m['sessions'][0];self.assertEqual(s['malformed_or_partial'],2);self.assertEqual(s['dropped_records'],2);self.assertEqual(len(s['boost_failures']),1)
   self.assertFalse(s['clean_terminal']);self.assertEqual((r/'trip-1.jsonl').read_bytes(),original)
if __name__=='__main__':unittest.main()
