"""Real host child processes and anonymous pipes; no live interfaces.
Does not emulate native starter semantics or exercise QNX name publication.
"""
import json,os,select,signal,subprocess,tempfile,threading,time,unittest
from pathlib import Path
from test_socketipc import pcap
ROOT=Path(__file__).resolve().parents[4]
BIN=Path(os.environ['SOCKETIPC_RECORDER']).resolve()
SERVICE=BIN.parent/'early_recorder-host'
NONCE='ab'*16
class Early(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.d=Path(self.t.name);self.source=self.d/'in.pcap';self.source.write_bytes(pcap([(1,2,b'',False)]));self.prefix=self.d/'out'
 def tearDown(self):self.t.cleanup()
 def args(self,*extra):return [str(BIN),'--offline',str(self.source),str(self.prefix),*map(str,extra)]
 def rows(self):return [json.loads(x) for x in self.prefix.with_suffix('.events.jsonl').read_text().splitlines()]
 def test_ready_after_initialized_outputs(self):
  rd,wr=os.pipe();p=subprocess.Popen(self.args('--ready-fd',wr,'--nonce',NONCE),pass_fds=(wr,),stdout=subprocess.PIPE,stderr=subprocess.PIPE);os.close(wr)
  with os.fdopen(rd,'rb') as f:line=f.readline()
  out,err=p.communicate(timeout=5);self.assertEqual(p.returncode,0,err)
  fields=line.decode().split();self.assertEqual(fields[:3],['READY',NONCE,str(p.pid)])
  self.assertTrue(self.rows()[0]['monotonic_s']<=float(fields[3]));self.assertEqual(self.rows()[-1]['reason'],'eof')
  self.assertTrue(self.prefix.with_suffix('.pcap').exists())
 def test_bad_channel_and_failed_init_never_ready(self):
  for source in ['missing',str(self.source)]:
   if source=='missing':
    rd,wr=os.pipe();args=[str(BIN),'--offline',str(self.d/'missing'),str(self.prefix),'--ready-fd',str(wr),'--nonce',NONCE]
    p=subprocess.Popen(args,pass_fds=(wr,),stderr=subprocess.PIPE);os.close(wr)
    with os.fdopen(rd,'rb') as f:self.assertEqual(f.read(),b'')
    p.communicate(timeout=5);self.assertNotEqual(p.returncode,0)
   else:
    with (self.d/'not-pipe').open('wb') as f:
     r=subprocess.run(self.args('--ready-fd',f.fileno(),'--nonce',NONCE),pass_fds=(f.fileno(),),capture_output=True)
     self.assertNotEqual(r.returncode,0);self.assertEqual(f.tell(),0)
 def test_combined_budget_and_one_shot(self):
  self.source.write_bytes(pcap([(i,16,b'x'*900,False) for i in range(100)]))
  r=subprocess.run(self.args('--max-bytes',8192),capture_output=True);self.assertEqual(r.returncode,3)
  self.assertLessEqual(sum(p.stat().st_size for p in self.d.glob('out.*')),8192)
  self.assertEqual(self.rows()[-1]['reason'],'limit')
  old={p:p.read_bytes() for p in self.d.glob('out.*')}
  self.assertNotEqual(subprocess.run(self.args(),capture_output=True).returncode,0)
  self.assertEqual(old,{p:p.read_bytes() for p in old})
 def test_initialization_is_in_lifetime(self):
  fifo=self.d/'blocked';os.mkfifo(fifo);self.source=fifo
  start=time.monotonic();r=subprocess.run(self.args('--seconds',2),capture_output=True,timeout=4)
  self.assertEqual(r.returncode,-signal.SIGALRM);self.assertLess(time.monotonic()-start,3)
  self.assertFalse(any(b'capture_summary' in p.read_bytes() for p in self.d.glob('out.events*')))
 def token(self):
  token=self.d/'armed';token.write_text(NONCE);token.chmod(0o600);return token
 def test_service_failed_exec_and_repeat(self):
  token=self.token();args=[str(SERVICE),'/nonexistent-recorder','--offline',str(self.source),str(self.prefix),str(token)]
  r=subprocess.run(args,capture_output=True,timeout=4);self.assertEqual(r.returncode,3);self.assertNotIn(b'VERIFIED_READY',r.stdout)
  self.assertEqual(token.with_suffix('.consumed').read_text(),NONCE)
  r=subprocess.run(args,capture_output=True,timeout=3);self.assertEqual(r.returncode,0);self.assertIn(b'already consumed',r.stderr)
 def test_service_live_readiness_crash_and_concurrency(self):
  token=self.token();fifo=self.d/'feed';os.mkfifo(fifo);release=threading.Event()
  def feed():
   try:
    with fifo.open('wb',buffering=0) as f:f.write(pcap([]));release.wait(6)
   except BrokenPipeError:pass
  args=[str(SERVICE),str(BIN),'--offline',str(fifo),str(self.prefix),str(token)]
  p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE);thread=threading.Thread(target=feed,daemon=True);thread.start()
  try:
   self.assertTrue(select.select([p.stdout],[],[],4)[0]);line=p.stdout.readline().decode();self.assertTrue(line.startswith('VERIFIED_READY '),line)
   # This is an independent host stand-in AFTER the pipe witness. It is not
   # an implementation/model of native starter startup or target inheritance.
   stand=subprocess.run(['/usr/bin/env'],env={'CAPTURE_READY_WITNESS':line.strip()},close_fds=True,capture_output=True,check=True)
   self.assertIn(NONCE.encode(),stand.stdout)
   other=subprocess.run(args,capture_output=True,timeout=2);self.assertEqual(other.returncode,0);self.assertIn(b'already consumed',other.stderr)
   child=int(line.split()[2]);os.kill(child,signal.SIGKILL)
   _,err=p.communicate(timeout=3);self.assertEqual(p.returncode,3);self.assertIn(b'factory process untouched',err)
  finally:
   release.set();thread.join(2)
   if p.poll() is None:p.terminate();p.communicate(timeout=3)
 def test_private_pipe_arguments_environment_and_descriptor_ownership(self):
  import sys
  probe=self.d/'probe';report=self.d/'probe.json'
  probe.write_text('#!'+sys.executable+'\n'+"import sys,os,time,json\na=sys.argv;fd=int(a[a.index('--ready-fd')+1]);nonce=a[a.index('--nonce')+1]\nfds=[]\nfor f in range(3,128):\n try: os.fstat(f);fds.append(f)\n except OSError: pass\nopen(os.environ['PROBE_REPORT'],'w').write(json.dumps(dict(args=a[1:],fds=fds,env=os.environ['PROBE_KEEP'])))\nos.write(fd,('READY %s %d %.9f\\n'%(nonce,os.getpid(),time.clock_gettime(time.CLOCK_MONOTONIC))).encode());os.close(fd);time.sleep(.2)\n")
  probe.chmod(0o700);token=self.token()
  with (self.d/'unrelated').open('w') as f:
   os.dup2(f.fileno(),65)
   try:
    r=subprocess.run([str(SERVICE),str(probe),'--offline',str(self.source),str(self.prefix),str(token)],env=dict(os.environ,PROBE_REPORT=str(report),PROBE_KEEP='original-environment'),pass_fds=(65,),capture_output=True,timeout=4)
   finally:os.close(65)
  self.assertEqual(r.returncode,0,r.stderr);row=json.loads(report.read_text())
  self.assertEqual(row['env'],'original-environment');self.assertEqual(row['args'][:3],['--offline',str(self.source),str(self.prefix)])
  self.assertNotIn(65,row['fds']);self.assertEqual(len(row['fds']),1)
 def test_native_gate_launches_real_inert_child_after_failure_timeout(self):
  import sys,shlex,xml.etree.ElementTree as E
  from verify_starter_dependencies import Native
  starter=ROOT/'outputs/v3-hu-storage-audit-2026-12-02/starter'
  root=E.fromstring((ROOT/'outputs/most-canvas-live-2026-11-19/preflight/files/f4afd63f4d9de5a9-starter.cfg').read_bytes())
  entry=next(p for p in root.find('ProcessTable') if p.findtext('Number')=='105')
  arguments=shlex.split(entry.findtext('Args'));observed=[]
  n=Native(starter)
  def launch():
   child=subprocess.run([sys.executable,'-c','import json,sys,os;print(json.dumps(dict(args=sys.argv[1:],env=os.environ["STAND_IN"])))',*arguments],env={'STAND_IN':'preserved'},close_fds=True,capture_output=True,check=True)
   observed.append(json.loads(child.stdout))
  n.launch_callback=launch;ready=n.ifaces[3];n.word(ready+8,0);n.word(ready+0x18,0)
  n.call(0x11745c,n.proc,4);self.assertEqual(observed,[])
  n.call(0x108d68,n.word(0x10382c),ready);n.call(0x1134ac,1);n.now=1.6;n.call(0x1134ac,1)
  n.call(0x115600,ready,-6)
  self.assertEqual(observed,[dict(args=arguments,env='preserved')])
  # No ready publication: actual native expiry drives the inert launch hook.
  # This does not claim QNX spawnp or its native argument/priority machinery.
 def test_configuration_restore_and_baseline_refusal(self):
  from prepare_early_config import prepare,restore
  baseline=ROOT/'outputs/most-canvas-live-2026-11-19/preflight/files/f4afd63f4d9de5a9-starter.cfg'
  out=self.d/'configuration'
  with self.assertRaisesRegex(ValueError,'REJECTED'):prepare(baseline,out)
  self.assertFalse(out.exists())
  m=prepare(baseline,out,reproduce_rejected=True)
  self.assertFalse(m['installation_eligible'])
  self.assertEqual((out/'restored-check.cfg').read_bytes(),baseline.read_bytes())
  bad=self.d/'unexpected.cfg';bad.write_bytes(baseline.read_bytes()+b' ')
  with self.assertRaises(AssertionError):prepare(bad,self.d/'refused',reproduce_rejected=True)
  with self.assertRaises(AssertionError):restore(bad,baseline,out/'manifest.json',self.d/'restore-refused')
  self.assertFalse((self.d/'refused').exists());self.assertFalse((self.d/'restore-refused').exists())
 def test_injected_reserve_partial_and_shutdown(self):
  shim=Path(os.environ['SOCKETIPC_FAULT_LIBRARY']).resolve()
  for mode in ('reserve','partial','shutdown'):
   self.prefix=self.d/mode
   env=dict(os.environ,DYLD_INSERT_LIBRARIES=str(shim),RECORDER_TEST_FAULT=mode)
   start=time.monotonic();r=subprocess.run(self.args('--seconds',2),env=env,capture_output=True,timeout=4)
   self.assertNotEqual(r.returncode,0,(mode,r.stderr))
   data=self.prefix.with_suffix('.events.jsonl').read_bytes()
   if mode=='reserve':
    summary=json.loads(data);self.assertEqual(summary['reason'],'storage_reserve');self.assertFalse(summary['capture_ready'])
   elif mode=='partial':self.assertIn(b'write_error',r.stderr)
   else:self.assertEqual(r.returncode,-signal.SIGALRM);self.assertLess(time.monotonic()-start,3)
 def test_shutdown_alarm_and_partial_write_are_detected(self):
  # Real process file-size quota: terminated writes cannot fabricate a valid
  # summary. SIGXFSZ and the missing summary are explicit incomplete evidence.
  import resource
  def limit():resource.setrlimit(resource.RLIMIT_FSIZE,(256,256));signal.signal(signal.SIGXFSZ,signal.SIG_DFL)
  r=subprocess.run(self.args(),capture_output=True,preexec_fn=limit,timeout=5)
  self.assertNotEqual(r.returncode,0)
  data=self.prefix.with_suffix('.events.jsonl').read_bytes();self.assertNotIn(b'capture_summary',data)
  self.assertLessEqual(len(data),256)
if __name__=='__main__':unittest.main()
