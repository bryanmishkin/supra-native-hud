import io,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/v22_menu_hud'))
from profile_bridge import ProfileObserver,decode_minimal
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.o=ProfileObserver(self.root,io.StringIO(),True)
  self.data=b'SUPRA-MINIMAL-1\nbrightness=75\ncolors=6,12,6\nlimit_mph=75\nhalf_ms=1000\npulses=3\n'
 def scalars(self,style='8'):
  self.o.line('SUPRA_NATIVE_STATE seq=1',0)
  for n,v in [('dashboard-mode','on'),('shift-light-enabled','off'),('shift-mode','flash'),('shift-rpm','6700'),('dashboard-style',style),('tach-color','5')]:
   self.o.line('SUPRA_NATIVE_FILE /var/opt/supra-hud/v1/'+n+' '+v,1);self.o.line('',2)
  self.o.line('SUPRA_NATIVE_PROFILE_HEX absent',3)
 def test_complete_eight_file_round_required(self):
  self.scalars();self.assertEqual(list(self.root.iterdir()),[])
  self.o.line('SUPRA_NATIVE_MINIMAL_HEX '+self.data.hex(),4)
  self.assertEqual((self.root/'minimal-display').read_bytes(),self.data);self.assertEqual(self.o.count,1)
 def test_malformed_or_unsafe_value_never_applies(self):
  for data in (self.data[:-1],self.data.replace(b'=75\n',b'=0\n'),self.data.replace(b'6,12,6',b'6,13,6'),self.data.replace(b'=1000',b'=10'),self.data.replace(b'pulses=3',b'pulses=4'),self.data+b'\n'):
   self.scalars();self.o.line('SUPRA_NATIVE_MINIMAL_HEX '+data.hex(),4);self.assertEqual(self.o.count,0)
 def test_absence_and_interruption_are_distinct(self):
  self.scalars();self.o.line('SUPRA_NATIVE_STATE seq=2',4);self.o.line('SUPRA_NATIVE_MINIMAL_HEX '+self.data.hex(),5);self.assertEqual(self.o.count,0)
  self.scalars();self.o.line('SUPRA_NATIVE_MINIMAL_HEX absent',5);self.assertEqual(self.o.count,1);self.assertIsNone(self.o.latest['minimal-display'])
 def test_all_styles_admitted_unknown_refused(self):
  for style in range(1,10):
   self.scalars(str(style));self.o.line('SUPRA_NATIVE_MINIMAL_HEX '+self.data.hex(),4);self.assertEqual((self.root/'dashboard-style').read_bytes(),(str(style)+'\n').encode())
  for bad in ('0','10'):
   self.scalars(bad);self.o.line('SUPRA_NATIVE_MINIMAL_HEX '+self.data.hex(),4);self.assertEqual(self.o.count,9)
if __name__=='__main__':unittest.main()
