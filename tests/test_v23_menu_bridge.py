"""A partial six-file observation cannot change the real worker preferences."""
import io,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/v22_menu_hud'))
from bridge import Observer,PREFIX
class SixFileBridge(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.journal=io.StringIO()
  self.o=Observer(self.root,self.journal,{'dashboard-style':('1','2','3'),'tach-color':('0','1','2','3','4','5')})
 def row(self,name,value):
  self.o.line(PREFIX+name+' '+value,1)
  if value!='absent':self.o.line('',2)
 def start(self):
  self.o.line('SUPRA_NATIVE_STATE seq=1',0)
  for n,v in [('dashboard-mode','on'),('shift-light-enabled','on'),('shift-mode','flash'),('shift-rpm','6700')]:self.row(n,v)
 def test_complete_round_only(self):
  self.start();self.row('dashboard-style','3');self.assertFalse(list(self.root.iterdir()))
  self.row('tach-color','5');self.assertEqual(self.o.count,1);self.assertEqual((self.root/'dashboard-style').read_bytes(),b'3\n');self.assertEqual((self.root/'tach-color').read_bytes(),b'5\n')
  self.assertEqual(len(json.loads(self.journal.getvalue())['files']),6)
 def test_invalid_new_choice_preserves_existing_round(self):
  self.test_complete_round_only()
  for name,value in [('dashboard-style','4'),('tach-color','6'),('tach-color','05')]:
   self.start();self.row(name,value);self.assertEqual(self.o.count,1);self.assertEqual((self.root/'tach-color').read_bytes(),b'5\n')
  self.assertGreaterEqual(self.o.rejected,3)
if __name__=='__main__':unittest.main()
