"""Persistent diagnostic peer + real supervisor endurance on isolated loopback ports.
Reuses the existing factory handoff/cleanup controls. No target interfaces.
"""
import collections,json,os,runpy,socket,struct,subprocess,sys,threading,time
from pathlib import Path
from v22_integration import V22Server
from standalone_integration import exact
import v2_integration
instances=[]
class PersistentPeer(V22Server):
 def __init__(self,mode,trigger):
  super().__init__('gears',trigger.parent);self.boost_mode=mode
  self.images=collections.deque(maxlen=8);self.requests=collections.deque(maxlen=128);self.sequences=collections.deque(maxlen=128);self.order=collections.deque(maxlen=128)
  self.total_requests=0;self.max_connection_requests=0;self.connection_requests=0;self.disconnected=0;instances.append(self)
 def start(self):
  offset=0 if os.environ.get('SUPRA_TEST_ORDINARY_PORTS')=='1' else 10000
  for port,fn in ((30502+offset,self.ric),(6801+offset,self.rpm)):
   s=socket.socket();s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(('127.0.0.1',port));s.listen();s.settimeout(.1);self.sockets.append(s)
   t=threading.Thread(target=self.serve,args=(s,fn),daemon=True);t.start();self.threads.append(t)
 def rpm(self,c):
  self.connections+=1;self.connection_requests=0
  try:
   while not self.stop:self.diagnostic(c)
  finally:self.disconnected+=1
 def diagnostic(self,c):
  n,kind=struct.unpack('>IH',exact(c,6));q=exact(c,n)
  assert kind==1 and len(q)==5 and q[:3]==b'\xf4\x12\x22'
  did=int.from_bytes(q[3:],'big');assert did in (0x4205,0x4201,0x5940)
  self.total_requests+=1;self.connection_requests+=1;self.max_connection_requests=max(self.max_connection_requests,self.connection_requests)
  if self.boost_mode=='timeout' and did!=0x5940 and time.monotonic()-self.begin>=float(os.environ.get('SUPRA_TEST_HEALTHY_SECONDS','0')):time.sleep(.108);return
  elapsed=time.monotonic()-self.begin
  raw=bytes([[0x0c,0xc0,0x81,0x82,0x84,0x88,0x90,0xa0][int(elapsed)%8]]) if did==0x5940 else (25600).to_bytes(2,'big')
  body=b'\x12\xf4\x62'+q[3:]+raw;c.sendall(struct.pack('>IH',len(body),1)+body)

out=Path(sys.argv[4]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
if os.environ.get('SUPRA_TEST_ORDINARY_PORTS')=='1':os.environ.pop('SUPRA_TEST_ISOLATED_PORTS',None)
else:os.environ['SUPRA_TEST_ISOLATED_PORTS']='1'
os.environ['SUPRA_TEST_MANUAL_GEAR']='1';os.environ['SUPRA_TEST_DASHBOARD']='1'
v2_integration.V2Servers=PersistentPeer
finished=threading.Event();observations=[]
def monitor():
 while not finished.wait(5):
  rows=[]
  ps=subprocess.run(['ps','-axo','pid,ppid,rss,comm'],capture_output=True,text=True,check=True)
  for line in ps.stdout.splitlines()[1:]:
   parts=line.strip().split(None,3)
   if len(parts)!=4:continue
   pid,parent,rss,comm=parts
   if (str(Path(sys.argv[1]).resolve())==comm and int(parent)==os.getpid()) or ('/release/supra-standalone-parked-qnx' in comm and int(parent) in {r['pid'] for r in rows}):
    fds=subprocess.run(['lsof','-nP','-p',pid,'-Ff'],capture_output=True,text=True)
    numeric=[l for l in fds.stdout.splitlines() if l.startswith('f') and l[1:].isdigit()]
    rows.append(dict(pid=int(pid),parent=int(parent),rss_kib=int(rss),fds=len(numeric),kind='worker' if '/release/' in comm else 'resident'))
  record=dict(elapsed=round(time.monotonic()-started,3),processes=rows,peers=[dict(connections=p.connections,requests=p.total_requests,uploads=p.uploads,max_connection_requests=p.max_connection_requests) for p in instances])
  observations.append(record)
  with (out.parent/'process-samples.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
started=time.monotonic();watcher=threading.Thread(target=monitor,daemon=True);watcher.start()
try:runpy.run_path(str(Path(__file__).with_name('v2_resident_integration.py')),run_name='__main__')
finally:
 finished.set();watcher.join()
 (out.parent/'persistent-peers.json').write_text(json.dumps([dict(connections=p.connections,requests=p.total_requests,uploads=p.uploads,max_connection_requests=p.max_connection_requests,disconnects=p.disconnected,errors=p.errors) for p in instances],indent=2)+'\n')
# Compare after warmup in each worker lifetime; factory handoffs create new PIDs.
by_pid={}
for record in observations:
 for p in record['processes']:by_pid.setdefault(p['pid'],[]).append(p)
summary=[]
for pid,rows in by_pid.items():
 if len(rows)<12:continue
 steady=rows[6:];rss=[r['rss_kib'] for r in steady];fds=[r['fds'] for r in steady]
 assert max(rss)-min(rss)<16384,(pid,'unbounded RSS growth',min(rss),max(rss))
 assert max(fds)-min(fds)<=3,(pid,'FD growth',min(fds),max(fds))
 summary.append(dict(pid=pid,kind=rows[0]['kind'],samples=len(rows),rss_min_kib=min(rss),rss_max_kib=max(rss),fd_min=min(fds),fd_max=max(fds)))
assert any(x['kind']=='worker' for x in summary),('no sustained worker samples',summary)
assert instances[0].max_connection_requests>=(15000 if os.environ.get('SUPRA_TEST_HEALTHY_SECONDS') else 200)
(out.parent/'memory-fds.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({'elapsed_seconds':time.monotonic()-started,'processes':summary}))
