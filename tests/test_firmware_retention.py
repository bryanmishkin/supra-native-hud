import hashlib,importlib.util,json,subprocess,sys,tempfile,unittest,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools/firmware_pipeline'))
import retain_support
class Retention(unittest.TestCase):
 def test_boot_dependencies(self):
  paths=['psdzdata/swe/flsl/flsl_00001af3.bin.001_000_000','psdzdata/swe/btld/btld_00001976.bin.001_000_000','psdzdata/swe/swfl/swfl_00003318.bin.001_000_000']
  listing='\n\n'.join(f'Path = {p}\nSize = 1\nCRC = D3D99E8B' for p in paths)
  self.assertEqual({r['path'] for r in retain_support.select(listing,True)},set(paths[:2]))
 def test_restore_and_dedup(self):
  with tempfile.TemporaryDirectory() as tmp:
   tmp=Path(tmp);root=tmp/'source';root.mkdir();rows=[]
   for name,data in [('a',b'same'),('b',b'same'),('psdzdata/swe/btld/btld_00001234.bin.001_000_000',b'unrelated')]:
    p=root/'verified'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);rows.append({'path':name,'size':len(data),'crc':f'{zlib.crc32(data):08X}','sha256':hashlib.sha256(data).hexdigest()})
   m=root/'manifest.json';m.write_text(json.dumps({'verified':True,'selected':rows}));out=tmp/'bundle'
   subprocess.run([sys.executable,str(ROOT/'tools/firmware_pipeline/retention_bundle.py'),'--manifest',str(m),'--out',str(out)],check=True,stdout=subprocess.DEVNULL)
   i=json.loads((out/'index.json').read_text());self.assertEqual(i['unique_payloads'],1);self.assertEqual(i['mapped_members'],2)
   joined=b''.join((out/p['file']).read_bytes() for p in i['parts']);self.assertEqual(hashlib.sha256(joined).hexdigest(),i['sha256'])
   restored=tmp/'restored'
   subprocess.run([sys.executable,str(ROOT/'tools/firmware_pipeline/restore_retention.py'),'--index',str(out/'index.json'),'--out',str(restored)],check=True,stdout=subprocess.DEVNULL)
   self.assertEqual((restored/'source/a').read_bytes(),b'same');self.assertEqual((restored/'source/b').read_bytes(),b'same')
   with zipfile.ZipFile(out/i['archive']) as z:
    coverage=json.loads(z.read('coverage.json'));self.assertEqual([z.read(r['blob']) for r in coverage['members']],[b'same',b'same'])
if __name__=='__main__':unittest.main()
