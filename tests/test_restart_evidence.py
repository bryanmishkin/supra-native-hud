import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import collect_restart_evidence as c


def lsline(path, size, kind='-'):
    return f'{kind}rw-------  1 0 0 {size} Dec 14 10:00 {path}\n'.encode()

class Remote:
    def __init__(self, data=b'crash evidence\x00', timeout=False):
        self.commands=[];self.data=data;self.timeout=timeout
    def run(self, cmd, timeout):
        self.commands.append(cmd)
        code=0;data=b''
        if cmd=='uname -a':data=b'QNX hu-omap 6.5.0 armle\n'
        elif cmd==c.listing(c.COUNTER):data=lsline(c.COUNTER,2)
        elif cmd==c.bounded_read(c.COUNTER,1):data=b'4\x00'
        elif cmd==c.listing(c.ROOTS[0],True):data=lsline('restart.log',len(self.data)) + lsline('watchdog',0,'p')
        elif cmd in [c.listing(x,True) for x in c.ROOTS[1:]]:code=3
        elif cmd==c.listing(c.ROOTS[0]+'/restart.log'):data=lsline(c.ROOTS[0]+'/restart.log',len(self.data))
        elif 'dd if=/fs/sda1/dump/restart.log' in cmd:
            if self.timeout:raise subprocess.TimeoutExpired(cmd,1,output=b'partial\x00',stderr=b'timeout')
            count=int(cmd.rsplit('count=',1)[1]);data=self.data[:count*c.BLOCK]
        return subprocess.CompletedProcess([],code,data,b'')

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.out=Path(self.tmp.name)/'new'
    def collect(self,r,**kw):return c.collect_crashes(r,self.out,reserve=0,**kw)
    def test_original_bytes_and_hashes(self):
        r=Remote();m=self.collect(r)
        item=next(x for x in m['files'] if x['path'].endswith('restart.log'))
        self.assertEqual(item['status'],'copied');self.assertEqual((self.out/'raw'/item['raw']).read_bytes(),r.data)
        self.assertTrue(any(x['reason']=='special/symlink or depth bound' for x in m['skipped']))
        self.assertFalse(any('/dev/' in x or 'watchdog' in x or 'processproblems' in x for x in r.commands))
        for x in m['records']:
            self.assertEqual(c.digest((self.out/'raw'/x['stdout']).read_bytes()),x['sha256'])
    def test_partial_is_not_complete(self):
        m=self.collect(Remote(b'x'*(c.BLOCK+10)),per_file=c.BLOCK,total_bytes=c.BLOCK*2)
        self.assertFalse(m['complete']);self.assertEqual(m['files'][-1]['status'],'changed_or_partial')
    def test_timeout_retains_partial_and_stops(self):
        m=self.collect(Remote(timeout=True));self.assertFalse(m['complete']);self.assertIn('Timeout',m['failure'])
        self.assertEqual((self.out/'raw'/m['records'][-1]['stdout']).read_bytes(),b'partial\x00')
    def test_existing_output_not_touched(self):
        self.out.mkdir();r=Remote()
        with self.assertRaises(FileExistsError):self.collect(r)
        self.assertEqual(r.commands,[])
    def test_no_free_space_refuses_before_read(self):
        with patch.object(c.shutil,'disk_usage',return_value=type('Space',(),{'free':0})()):m=self.collect(Remote())
        self.assertIn('space',m['failure']);self.assertEqual(m['records'],[])
    def test_listing_not_guessed(self):
        with self.assertRaises(ValueError):c.parse_listing(b'unknown format\n')
        rows=c.parse_listing(lsline('a b.log',3)+b'lrwxrwxrwx 1 0 0 3 Dec 14 10:00 link -> /dev/starter/watchdog\n')
        self.assertEqual(rows[0]['name'],'a b.log');self.assertEqual(rows[1]['kind'],'l')
    def test_real_host_read_is_bounded_and_refuses_special(self):
        root=Path(self.tmp.name);f=root/'a b';f.write_bytes(b'x'*(c.BLOCK+10))
        p=subprocess.run(['sh','-c',c.bounded_read(str(f),1)],capture_output=True,timeout=3)
        self.assertEqual(p.returncode,0);self.assertEqual(len(p.stdout),c.BLOCK)
        link=root/'link';link.symlink_to(f);fifo=root/'fifo';os.mkfifo(fifo)
        for path in [link,fifo]:
            p=subprocess.run(['sh','-c',c.bounded_read(str(path),1)],capture_output=True,timeout=3)
            self.assertEqual(p.returncode,4);self.assertEqual(p.stdout,b'')
    def test_session_logs_first_and_never_installs(self):
        calls=[]
        def hud(remote,out,baseline):calls.append('hud');return dict(collection_finished=True,identity_matches=True)
        def crashes(remote,out,**kw):calls.append('restart');return dict(complete=True)
        with patch.object(c.hud,'collect',hud),patch.object(c,'collect_crashes',crashes):m=c.collect_session(lambda:Remote(),self.out)
        self.assertEqual(calls,['hud','restart']);self.assertTrue(m['no_installation_performed'])
    def test_hud_failure_does_not_open_second_phase(self):
        with patch.object(c.hud,'collect',return_value=dict(collection_finished=False,identity_matches=None)),patch.object(c,'collect_crashes',side_effect=AssertionError('must not run')):
            m=c.collect_session(lambda:self.fail('must not reconnect'),self.out)
        self.assertTrue(m['missing_restart_collection'])
    def test_offline_default_never_connects(self):
        with patch.object(sys,'argv',['collector']),patch('builtins.print') as output:c.main()
        self.assertTrue(json.loads(output.call_args.args[0])['offline'])
    def test_22_identity_and_all_eight_preferences(self):
        from frame_stability_upgrade_contract import installed_contract
        from organized_menu_upgrade import CANDIDATE
        p=c.hud.plan(c.BASELINE);h,paths=installed_contract()
        self.assertEqual({x['source_path']:x['expected_sha256'] for x in p if x['group']=='installed-identity'},{paths[n]:v for n,v in h.items()})
        self.assertEqual({x['source_path']:x['expected_sha256'] for x in p if x['group']=='menu-identity'},{c.hud.DEST+'/'+n:v for n,v in CANDIDATE.items()})
        for n in c.hud.PREFERENCES:self.assertEqual(sum(x['source_path']==c.hud.ROOT+'/'+n for x in p),2)
if __name__=='__main__':unittest.main()
