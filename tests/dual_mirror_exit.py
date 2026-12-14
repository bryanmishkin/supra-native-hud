#!/usr/bin/env python3
"""Real host dual worker, modeled telemetry/receiver. No native HU reboot claim."""
import argparse,json,os,shutil,subprocess,tempfile,time
from pathlib import Path
from v22_integration import V22Server
from rpm_resident_recovery import wait,rows

p=argparse.ArgumentParser(description=__doc__)
for k in ('worker','profile','out'):p.add_argument('--'+k,type=lambda x:Path(x).resolve(),required=True)
a=p.parse_args();a.out.mkdir(exist_ok=False,parents=True);summary=[]
for mode in ('mode-change','diagnostic-stall'):
 root=Path(tempfile.mkdtemp(prefix='mirror-exit-'));server=V22Server('gears',root);server.start()
 (root/'dsi').mkdir();control=root/'source';control.write_text('normal\n')
 settings=root/'cluster';settings.write_text('SUPRA-CLUSTER-1\nmode=0\nlayout=0\nslots=1,2,3,4\n');settings.chmod(0o600)
 env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
 env.update(SUPRA_TEST_DSI_DIR=str(root/'dsi'),SUPRA_TEST_DSI_CONTROL=str(control),SUPRA_CLUSTER_DISPLAY_FILE=str(settings),SUPRA_CLUSTER_PRODUCER='/does-not-exist/must-not-start-in-mirror')
 proc=subprocess.Popen([str(a.worker),'--parked-v2-wide-combined-candidate',str(a.profile),*(['127.0.0.1']*3),'test-only','8',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 try:
  wait(lambda:server.uploads>=5)
  if mode=='mode-change':
   tmp=root/'cluster.new';tmp.write_text(settings.read_text().replace('mode=0','mode=1'));tmp.chmod(0o600);tmp.replace(settings)
  else:control.write_text('drop-diagnostic\n')
  stdout,stderr=proc.communicate(timeout=10);(root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr);outcome=json.loads(stdout)
  expected='cluster_configuration_changed' if mode=='mode-change' else 'diagnostic_transport:reply stuck'
  assert outcome['reason']==expected and outcome['cleanup_verified'] and not server.resources and not server.errors,(mode,outcome,server.errors)
  events=rows(root/'journal');assert not any(e.get('cluster_process') for e in events)
  done=[e for e in events if 'cluster_producer_cleanup' in e];assert len(done)==1 and done[0]['cluster_producer_cleanup'] and done[0]['cluster_snapshots']==0
  summary.append(dict(case=mode,outcome=outcome,worker_returncode=proc.returncode,no_cluster_helper_started=True,passed=True))
  print(mode,'clean host exit; no cluster helper',flush=True)
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=8)
  server.close();shutil.copytree(root,a.out/mode,ignore=shutil.ignore_patterns('*.handoff'));shutil.rmtree(root)
  (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
