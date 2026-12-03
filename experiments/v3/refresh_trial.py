#!/usr/bin/env python3
"""Isolated host worker cadence experiment. All peers are loopback fixtures.
Original worker/feed sources are copied, not edited. No vehicle builds produced.
"""
import argparse,hashlib,json,os,statistics,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));from v2_integration import V2Servers
CASES=[(100,100),(50,100),(33,100),(50,20),(33,20)]
def prepare(out):
 original=(ROOT/'tools/supra_standalone.cpp').read_text();stub=(ROOT/'tests/factory_rpm_stub.cpp').read_text();records=[]
 for cadence,feed in CASES:
  d=out/f'{cadence}-{feed}';d.mkdir(parents=True,exist_ok=True)
  needle='(wide?100:250)';assert original.count(needle)==1
  source=original.replace(needle,f'(wide?{cadence}:250)')
  needle=r'\"frame\":%u}\n';assert source.count(needle)==1
  source=source.replace(needle,r'\"frame\":%u,\"presented_ms\":%llu}\n')
  needle='(unsigned long long)stamp,frames);';assert source.count(needle)==1
  source=source.replace(needle,'(unsigned long long)stamp,frames,(unsigned long long)now());')
  (d/'worker.cpp').write_text(source)
  altered=stub.replace('ms()/100*100',f'ms()/{feed}*{feed}').replace('((ms()-initial)/100)',f'(((ms()-initial)/{feed})%50)')
  (d/'feed.cpp').write_text(altered)
  command=['c++','-O2','-std=c++98','-Wall','-Wextra','-Werror','-DSUPRA_TEST','-DSUPRA_FACTORY_RPM','-I'+str(ROOT/'vendor/nbt/src'),'-I'+str(ROOT/'src')]+[str(ROOT/'src'/n) for n in ['hud_core.cpp','tach_bitmap.cpp','standalone_wire.cpp','navigation_guard.cpp']]+[str(d/'feed.cpp'),str(d/'worker.cpp'),'-lpcap','-pthread','-o',str(d/'worker')]
  subprocess.run(command,check=True);records.append({'cadence_ms':cadence,'fixture_feed_ms':feed,'original_worker_sha256':hashlib.sha256(original.encode()).hexdigest(),'experimental_worker_sha256':hashlib.sha256(source.encode()).hexdigest()})
 (out/'builds.json').write_text(json.dumps(records,indent=2))
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--profile',type=Path);p.add_argument('--prepare-only',action='store_true');a=p.parse_args();a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=True)
 if not (a.out/'builds.json').exists():prepare(a.out)
 if a.prepare_only:return
 assert a.profile and a.profile.is_file();results=[]
 for cadence,feed in CASES:
  for pressure in ('positive','timeout'):
   d=a.out/f'{cadence}-{feed}'
   with tempfile.TemporaryDirectory(prefix='v3-refresh-') as tmp:
    tmp=Path(tmp);server=V2Servers(pressure,tmp/'trigger');server.expected_pixels=230*36;server.start()
    try:
     env=dict(os.environ,SUPRA_TEST_RPM_RAMP='1')
     cmd=[str(d/'worker'),'--parked-v2-wide-combined-candidate',str(a.profile.resolve()),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','4',str(tmp/'journal')]
     run=subprocess.run(cmd,env=env,text=True,capture_output=True,timeout=12);report=json.loads(run.stdout)
     assert run.returncode==0 and report['cleanup_verified'] and not server.resources and not server.errors,(report,run.stderr,server.errors)
     log=(tmp/'journal').read_text();(d/f'{pressure}.jsonl').write_text(log);rows=[json.loads(line) for line in log.splitlines()];samples=[r for r in rows if 'presented_ms' in r]
     ages=[r['presented_ms']-r['sample_ms'] for r in samples];gaps=[b['sample_ms']-a['sample_ms'] for a,b in zip(samples,samples[1:])]
     assert ages and min(ages)>=0 and max(ages)<=300
     results.append(dict(cadence_ms=cadence,fixture_feed_ms=feed,pressure=pressure,frames=report['frames'],uploads=server.uploads,median_sample_gap_ms=statistics.median(gaps),max_sample_gap_ms=max(gaps),p99_sample_to_worker_completion_ms=sorted(ages)[int(.99*(len(ages)-1))],max_sample_to_worker_completion_ms=max(ages),cleanup=True))
     (a.out/'results.json').write_text(json.dumps({'scope':__doc__,'cases':results},indent=2))
    finally:server.close()
 print(json.dumps(results,indent=2))
if __name__=='__main__':main()
