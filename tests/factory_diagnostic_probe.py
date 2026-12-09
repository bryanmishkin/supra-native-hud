"""Actual host CLI with disclosed MOST stub; no target service execution."""
import argparse,json,os,subprocess
from pathlib import Path

def run(worker,out):
 out.mkdir(parents=True,exist_ok=False)
 expected=out/'modeled-identity.bin';expected.write_bytes(bytes.fromhex('62f101')+bytes(65))
 mismatch=out/'wrong-identity.bin';mismatch.write_bytes(bytes.fromhex('62f101')+bytes(64)+b'\x01')
 env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')};results=[]
 for case in ('complete','identity-mismatch','missing-provider','late-reply','malformed-identity'):
  local=dict(env);identity=mismatch if case=='identity-mismatch' else expected
  if case=='missing-provider':local['SUPRA_TEST_NO_FACTORY_DIAGNOSTICS']='1'
  if case=='late-reply':local['SUPRA_TEST_FACTORY_DIAGNOSTIC_DELAY_MS']='1100'
  if case=='malformed-identity':identity=out/'malformed.bin';identity.write_bytes(b'no')
  p=subprocess.run([str(worker),'--probe-factory-diagnostic-metrics',str(identity)],env=local,capture_output=True,timeout=22)
  (out/(case+'.stdout')).write_bytes(p.stdout);(out/(case+'.stderr')).write_bytes(p.stderr)
  rows=[json.loads(x) for x in p.stdout.decode().splitlines()];queries=[r['request_hex'] for r in rows if 'request_hex' in r]
  if case=='complete':
   assert p.returncode==0 and queries==['22f101','224205','224201','225940','0100','0120','0140','015c','0105','0142','010d','0133'],queries
   assert rows[-1]['probe_complete'] and not rows[-1]['physical_cold_start_qualified']
  else:
   assert p.returncode==2 and queries==([] if case=='malformed-identity' else ['22f101']),(case,p.stdout,p.stderr)
   assert not any(r.get('identity_verified') for r in rows)
  assert all(r.get('hud_writes',0)==0 for r in rows)
  results.append(dict(case=case,exit_code=p.returncode,requests=queries,fixture='modeled MOST, actual host CLI'))
 (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('worker',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.worker.resolve(),a.out.resolve())
