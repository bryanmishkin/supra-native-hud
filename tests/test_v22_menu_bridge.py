import io,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools/v22_menu_hud'))
from bridge import Observer,NAMES,PREFIX

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.log=io.StringIO(); self.b=Observer(self.root,self.log)
    def frame(self,values,ending=True):
        lines=['SUPRA_NATIVE_STATE seq=1']
        for name,value in zip(NAMES,values):
            lines.append(PREFIX+name+' '+value)
            if value!='absent':lines.append('')
        for n,line in enumerate(lines if ending else lines[:-1]):self.b.line(line,n)
    def test_observed_bytes_and_absence(self):
        self.frame(['off','on','flash','6700'])
        self.assertEqual((self.root/'shift-rpm').read_bytes(),b'6700\n')
        self.assertEqual(self.b.count,1)
        self.frame(['absent']*4); self.assertEqual(list(self.root.iterdir()),[])
    def test_incomplete_round_writes_nothing(self):
        self.frame(['on','off','steady','6700'],False)
        self.assertEqual(list(self.root.iterdir()),[])
        self.b.line('SUPRA_NATIVE_STATE seq=2',1); self.assertEqual(self.b.rejected,1)
    def test_invalid_source_never_becomes_default(self):
        for value in ['../bad','7001','7100','999','bad','6500\x00']:
            self.frame(['on','on','steady',value]); self.assertIsNone(self.b.latest)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_duplicate_or_missing_newline_is_rejected(self):
        self.b.line('SUPRA_NATIVE_STATE seq=1',0)
        self.b.line(PREFIX+'dashboard-mode on',1)
        self.b.line(PREFIX+'dashboard-mode off',2)
        self.assertIsNone(self.b.round); self.assertEqual(self.b.count,0)
    def test_repeated_observation_does_not_rewrite(self):
        self.frame(['on','on','steady','6500']); old=(self.root/'shift-rpm').stat().st_mtime_ns
        self.frame(['on','on','steady','6500'])
        self.assertEqual(old,(self.root/'shift-rpm').stat().st_mtime_ns)
        self.assertEqual(self.b.count,2)
    def test_ui_state_alone_cannot_choose_settings(self):
        self.b.line('SUPRA_NATIVE_STATE dashboard=0 rpm=1000',1)
        self.assertIsNone(self.b.latest); self.assertEqual(list(self.root.iterdir()),[])

if __name__=='__main__':unittest.main()
