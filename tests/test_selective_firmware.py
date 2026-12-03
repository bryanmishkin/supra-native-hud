import importlib.util,tempfile,unittest,zlib
from pathlib import Path
spec=importlib.util.spec_from_file_location('selective',Path(__file__).resolve().parents[1]/'tools/firmware_pipeline/selective.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
class Selective(unittest.TestCase):
 def listing(self,name,kind,data=b'ab'):
  return 'Path = psdzdata/swe/swfl/swfl_'+name+'.'+kind+'.008_000_000\nSize = '+str(len(data))+'\nCRC = '+f'{zlib.crc32(data):08X}'+'\n\n'
 def test_targets_and_markers(self):
  text=self.listing('000051d7','bin')+self.listing('000051d7','xml')+self.listing('000051d7','bsw',b'')+self.listing('00005ffc','bin')
  self.assertEqual(len(s.plan(s.parse_listing(text))),2)
 def test_missing_pair(self):
  with self.assertRaises(ValueError):s.plan(s.parse_listing(self.listing('000051d7','bin')))
 def test_traversal(self):
  with self.assertRaises(ValueError):s.parse_listing(self.listing('000051d7','bin').replace('psdzdata/','../'))
 def test_duplicate(self):
  with self.assertRaises(ValueError):s.parse_listing(self.listing('000051d7','bin')*2)
 def test_corruption_and_unexpected_member(self):
  rows=s.plan(s.parse_listing(self.listing('000051d7','bin')+self.listing('000051d7','xml')))
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp)
   for r in rows:p=root/r['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'ab')
   self.assertEqual(len(s.verify(root,rows)),2)
   (root/rows[0]['path']).write_bytes(b'ac')
   with self.assertRaises(ValueError):s.verify(root,rows)
   (root/rows[0]['path']).write_bytes(b'ab');(root/'other').write_bytes(b'')
   with self.assertRaises(ValueError):s.verify(root,rows)
if __name__=='__main__':unittest.main()
