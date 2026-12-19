#!/usr/bin/env python3
"""Real-process controls for the independent simulated telemetry publisher."""
import json,subprocess,sys,tempfile,time,unittest
from pathlib import Path
SOURCE=Path(__file__).resolve().parents[1]/'tools/dual_display_20261212/telemetry_source.py'
class SourceTests(unittest.TestCase):
 def exercise(self, stop):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);cmd=[sys.executable,str(SOURCE)]
   for k,n in [('path','rpm'),('log','samples'),('stop','stop'),('result','result')]:cmd+=['--'+k,str(p/n)]
   cmd+=['--seconds','1.3','--period','0.02']
   child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   try:
    deadline=time.monotonic()+2
    while not (p/'rpm.index').exists() and time.monotonic()<deadline:time.sleep(.01)
    self.assertTrue((p/'rpm.index').exists())
    # CPU work in the parent must not hold the publisher's interpreter lock.
    end=time.monotonic()+.4
    while time.monotonic()<end:sum(range(10000))
    if stop:(p/'stop').touch()
    stdout,stderr=child.communicate(timeout=3);self.assertEqual(child.returncode,0,stderr)
    rows=[json.loads(x) for x in (p/'samples').read_text().splitlines()]
    result=json.loads((p/'result').read_text());self.assertEqual(result['stop_observed'],stop)
    self.assertGreaterEqual(len(rows),10)
    self.assertEqual([x['index'] for x in rows],list(range(len(rows))))
    self.assertTrue(all(x['published_ms']>=x['at_ms'] for x in rows))
    self.assertEqual(set(x['rpm'] for x in rows),{6300,6600})
    value,stamp=(p/'rpm').read_text().split();self.assertEqual((int(value),int(stamp)),(rows[-1]['rpm'],rows[-1]['at_ms']))
    self.assertLess(result['maximum_sample_gap_ms'],300)
    original=(p/'samples').read_bytes()
    again=subprocess.run(cmd,capture_output=True);self.assertNotEqual(again.returncode,0)
    self.assertEqual((p/'samples').read_bytes(),original)
   finally:
    if child.poll() is None:child.terminate();child.wait(timeout=3)
 def test_owned_stop(self):self.exercise(True)
 def test_bounded_exit(self):self.exercise(False)
if __name__=='__main__':unittest.main()
