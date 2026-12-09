import io,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/v22_menu_hud'))
from profile_bridge import ProfileObserver,NAME,decode_profile

class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  self.o=ProfileObserver(self.root,io.StringIO());self.data=b'SUPRA-DISPLAY-21\ncolor=12\nslots=5,6,7,8,9\nwarnings=4,7,6\n'
 def scalars(self,style='3'):
  self.o.line('SUPRA_NATIVE_STATE seq=1',0)
  for n,v in [('dashboard-mode','on'),('shift-light-enabled','off'),('shift-mode','flash'),('shift-rpm','6700'),('dashboard-style',style),('tach-color','5')]:
   self.o.line('SUPRA_NATIVE_FILE /var/opt/supra-hud/v1/'+n+' '+v,1);self.o.line('',2)
 def test_no_write_until_complete_native_round(self):
  self.scalars();self.assertEqual(list(self.root.iterdir()),[])
  self.o.line('SUPRA_NATIVE_PROFILE_HEX '+self.data.hex(),3)
  self.assertEqual((self.root/NAME).read_bytes(),self.data);self.assertEqual(self.o.count,1)
  self.assertEqual(decode_profile(self.data)['slots'],[5,6,7,8,9])
 def test_truncated_invalid_out_of_range_and_noncanonical_never_apply(self):
  for data in (self.data[:-1],self.data.replace(b'12',b'13'),self.data.replace(b'5,6',b'05,6'),self.data+b'\n'):
   self.scalars();self.o.line('SUPRA_NATIVE_PROFILE_HEX '+data.hex(),3)
   self.assertEqual(list(self.root.iterdir()),[])
 def test_absent_and_interrupted_rounds_are_distinct(self):
  self.scalars();self.o.line('SUPRA_NATIVE_STATE seq=2',4);self.o.line('SUPRA_NATIVE_PROFILE_HEX '+self.data.hex(),5)
  self.assertEqual(self.o.count,0);self.assertEqual(list(self.root.iterdir()),[])
  self.scalars();self.o.line('SUPRA_NATIVE_PROFILE_HEX absent',6)
  self.assertEqual(self.o.count,1);self.assertIsNone(self.o.latest[NAME]);self.assertFalse((self.root/NAME).exists())
 def test_ramp_admitted_but_unknown_style_refused(self):
  self.scalars('4');self.o.line('SUPRA_NATIVE_PROFILE_HEX '+self.data.hex(),3)
  self.assertEqual((self.root/'dashboard-style').read_bytes(),b'4\n')
  self.scalars('5');self.o.line('SUPRA_NATIVE_PROFILE_HEX '+self.data.hex(),3)
  self.assertEqual((self.root/'dashboard-style').read_bytes(),b'4\n');self.assertEqual(self.o.count,1)

if __name__=='__main__':unittest.main()
