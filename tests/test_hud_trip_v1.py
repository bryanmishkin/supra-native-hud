import sys,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import hud_trip_v1 as m

class Fake:
    def __init__(self,stopped=False,clean=True,advance=True):
        self.commands=[];self.stopped=stopped;self.clean=clean;self.advance=advance;self.n=0
    def run(self,c,**kw):
        self.commands.append(c);data=b'';rc=0
        if c=='uname -a':data=b'QNX hu-omap 6.5.0'
        elif c=='df -g /fs/sda0':data=b'rdonly'
        elif c.startswith('slay -p '):data=b'123\n';rc=1
        elif c.startswith('pidin '):data=b'ff-experimental.so'
        elif c==m.STOP:
            data=b'CLEAN' if self.clean else b'UNKNOWN';self.stopped=self.clean
        elif c.endswith('/enabled'):data=b'SUPRA-PERSISTENT-1\n'
        elif c=='test ! -e '+m.STATE+'/resident.status':rc=1
        elif c.endswith('/resident.status'):data=b'STOPPED\n' if self.stopped else b'RUNNING\n'
        elif c.endswith('/acceptance.json'):data=b'{"worker_running":true,"quarantined":false}'
        elif c.endswith('/active.jsonl'):
            self.n+=int(self.advance);data=json.dumps(dict(frame=self.n,sample_ms=self.n,rpm=800)).encode()
        elif c.endswith('/heartbeat'):
            self.n+=int(self.advance);data=str(self.n).encode()
        return SimpleNamespace(stdout=data,stderr=b'',returncode=rc)

class Checks(unittest.TestCase):
    def run_phase(self,f,phase='pause',**kw):
        with tempfile.TemporaryDirectory() as d,patch.object(m,'contract',return_value=({},{})),patch.object(m,'verify',return_value=[{}]*15):
            return m.execute(f,phase,Path(d)/'result',closed=True,visible=True,sleep=lambda _:None,**kw)
    def test_pause_only_cooperative_write(self):
        f=Fake();r=self.run_phase(f);self.assertTrue(r['passed']);self.assertEqual(f.commands.count(m.STOP),1)
        self.assertFalse(any(' > ' in c or c.startswith(('rm ','chmod ','mkdir ')) for c in f.commands))
    def test_already_stopped_no_stop(self):
        f=Fake(stopped=True);self.run_phase(f);self.assertNotIn(m.STOP,f.commands)
    def test_running_terminal_file_absent(self):
        class Missing(Fake):
            def run(self,c,**kw):
                r=super().run(c,**kw)
                if not self.stopped and c=='test ! -e '+m.STATE+'/resident.status':r.returncode=0
                if not self.stopped and c=='cat '+m.STATE+'/resident.status':r.returncode=1;r.stdout=b''
                return r
        f=Missing();self.assertTrue(self.run_phase(f)['passed']);self.assertEqual(f.commands.count(m.STOP),1)
    def test_existing_unreadable_terminal_file_blocks_stop(self):
        class Unreadable(Fake):
            def run(self,c,**kw):
                r=super().run(c,**kw)
                if c=='cat '+m.STATE+'/resident.status':r.returncode=1
                return r
        f=Unreadable()
        with self.assertRaises(RuntimeError):self.run_phase(f)
        self.assertNotIn(m.STOP,f.commands)
    def test_unclean_stop_fails(self):
        with self.assertRaises(ValueError):self.run_phase(Fake(clean=False))
    def test_capture_never_stops(self):
        f=Fake();self.run_phase(f,'capture');self.assertNotIn(m.STOP,f.commands)
    def test_return_requires_progress(self):
        self.assertTrue(self.run_phase(Fake(),'verify-return')['runtime_restored_verified'])
        with self.assertRaises(ValueError):self.run_phase(Fake(advance=False),'verify-return')
    def test_hash_failure_blocks_pause(self):
        f=Fake()
        with tempfile.TemporaryDirectory() as d,patch.object(m,'contract',return_value=({},{})),patch.object(m,'verify',side_effect=ValueError('hash')):
            with self.assertRaises(ValueError):m.execute(f,'pause',Path(d)/'out',closed=True)
        self.assertNotIn(m.STOP,f.commands)
    def test_missing_confirmation_before_io(self):
        f=Fake()
        with self.assertRaises(ValueError):m.execute(f,'pause',Path('/unused'))
        self.assertFalse(f.commands)
    def test_default_no_remote(self):
        with patch.object(sys,'argv',['runner','pause']),patch.object(m,'Remote',side_effect=AssertionError('network')):m.main()
if __name__=='__main__':unittest.main()
