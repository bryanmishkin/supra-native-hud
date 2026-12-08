import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from analyze_metric_timing import analyze
class Timing(unittest.TestCase):
 def run_rows(self,rows,tail=b''):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'journal';p.write_bytes(b''.join(json.dumps(r).encode()+b'\n' for r in rows)+tail);return analyze(p)
 def sample(self,id=1):return dict(metric_frame=id,render_ms=110,sources=[dict(slot=i,metric=i,source_ms=100,valid=True,clock_origin='local_receipt') for i in range(5)])
 def test_frozen_correlation(self):
  rows=[self.sample(),dict(metric_outcome=1,stage='selection_ack',at_ms=125),self.sample(2),dict(metric_outcome=2,stage='unchanged_not_uploaded',at_ms=130)]
  r=self.run_rows(rows,b'{"partial"');self.assertEqual(r['metrics']['0:local_receipt']['max_ms'],25);self.assertEqual(r['unchanged_not_uploaded'],1);self.assertTrue(r['partial_trailing_line_excluded'])
 def test_no_guessing(self):
  for rows in ([dict(metric_outcome=1,stage='selection_ack',at_ms=125)],[self.sample(),self.sample()],[self.sample(),dict(metric_outcome=1,stage='selection_ack',at_ms=90)]):
   with self.assertRaises(ValueError):self.run_rows(rows)
 def test_duplicate_json_keys(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'journal';p.write_text('{"metric_frame":1,"metric_frame":2}\n')
   with self.assertRaises(ValueError):analyze(p)
 def test_no_freshness_invention(self):
  row=self.sample();row['sources'][0]['valid']=False;r=self.run_rows([row,dict(metric_outcome=1,stage='selection_ack',at_ms=125)]);self.assertNotIn('0:local_receipt',r['metrics'])
if __name__=='__main__':unittest.main()
