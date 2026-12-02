"""Check bounded heap accounting and reject inconsistent snapshot structure."""
import importlib.util,struct,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('heap_stats',Path(__file__).with_name('heap_stats.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class HeapTests(unittest.TestCase):
 def setUp(self):
  self.cells={};self.base=0x1200000
  self.put(m.GLOBAL,1);self.put(m.STATE+0xc,0x3d8);self.put(m.STATE+0x18,self.base+0x100)
  self.put(m.STATE+0x1b0,0x500);self.put(m.STATE+0x1b4,0x500)
  for i,v in enumerate((self.base,0x500,0,0)):self.put(m.SEGMENT_HEAD+4*i,v)
  self.put(self.base+4,0x103)
 def put(self,a,v):self.cells[a]=struct.pack('<I',v)
 def read(self,a,n):return b''.join(self.cells.get(p,b'\0'*4) for p in range(a,a+n,4))
 def test_used_and_free_accounting(self):
  r=m.heap_stats(self.read);self.assertEqual(r['in_use_bytes'],0x100);self.assertEqual(r['free_bytes'],0x400);self.assertEqual(r['used_chunk_count'],1)
 def test_bad_size_rejected(self):
  self.put(self.base+4,0)
  with self.assertRaises(ValueError):m.heap_stats(self.read)
 def test_segment_cycle_rejected(self):
  self.put(m.SEGMENT_HEAD+8,m.SEGMENT_HEAD)
  with self.assertRaises(ValueError):m.heap_stats(self.read)
 def test_short_snapshot_rejected(self):
  with self.assertRaises(ValueError):m.snapshot_reader(b'\0'*4,0)(4,4)
if __name__=='__main__':unittest.main()
