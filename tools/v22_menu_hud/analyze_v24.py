"""Full-pixel correlation for native public2.1 menu / stock receiver rehearsal."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
from profile_bridge import NAME,decode_profile

def analyze(evidence,run_name):
 d=evidence/'combined';native=evidence/'cache/runs'/run_name
 load=lambda n:json.loads((d/n).read_text())
 rows=lambda n:[json.loads(x) for x in (d/n).read_text().splitlines()]
 complete=load('completed.json');cleanup=load('cleanup.json')
 assert complete['passed'] and complete['receiver_inputs_unchanged']
 assert not cleanup['errors'] and not cleanup['remaining_resources']
 transactions=rows('transactions.jsonl');samples=rows('display-samples.jsonl');stages=load('stages.json')
 rounds={r['round']:r for r in rows('preference-bridge.jsonl')}
 uploads=[r for r in transactions if r['method']==3]
 assert all(r['return_code']==0 for r in transactions)
 def settings(files):
  defaults={'dashboard-mode':b'on\n','shift-light-enabled':b'on\n','shift-mode':b'steady\n','shift-rpm':b'6500\n','dashboard-style':b'1\n','tach-color':b'0\n'}
  scalar={n:(defaults[n] if files[n] is None else bytes.fromhex(files[n]['hex'])).decode() for n in defaults}
  profile=files[NAME]
  scalar[NAME]=decode_profile(bytes.fromhex(profile['hex'])) if profile else dict(color=int(scalar['tach-color']),slots=[0,1,2,3,4],warnings=[4,7,6])
  return scalar
 proofs=[];matches={};clean={}
 for stage in stages:
  label=stage['label'];saved=settings(rounds[stage['bridge_round']]['files'])
  assert stage['files']=={n:None if v is None else v['hex'] for n,v in rounds[stage['bridge_round']]['files'].items()}
  if label in ('v24-off-before-restart','v24-restored-off','v24-final-withdrawal'):
   for display in ('hud','cluster'):
    before=Image.open(d/f'baseline-{display}.png').convert('RGB');after=Image.open(d/f'{label}-{display}.png').convert('RGB')
    assert before.size==after.size and ImageChops.difference(before,after).getbbox() is None
    clean[label+'-'+display]=0
   continue
  accepted=[]
  for sample in samples:
   if not stage['start_ns']+1_000_000_000<=sample['monotonic_ns']<=stage['end_ns']:continue
   prior=[u for u in uploads if u['rgb_sha256']==sample['crop_sha256'] and u['monotonic_ns']<=sample['monotonic_ns'] and settings(rounds[u['bridge_round']]['files'])==saved]
   if prior:accepted.append((sample,prior[-1]))
  assert accepted,('No full230x36 display from observed saved state',label)
  matches[label]={s['crop_sha256'] for s,u in accepted}
  proofs.append(dict(stage=label,saved=saved,full_frame_matches=len(accepted),example=dict(display=accepted[0][0],upload=accepted[0][1])))
 for a,b in [('v24-wave-light-off','v24-converge'),('v24-converge','v24-orbit'),('v24-orbit','v24-ice-blue'),('v24-ice-blue','v24-oil'),('v24-oil','v24-oil-voltage'),('v24-oil-voltage','v24-warning-white'),('v24-light-off','v24-light-on')]:
  assert matches[a].isdisjoint(matches[b]),('Expected visible change',a,b)
 assert matches['v24-flashing'] & matches['v24-light-on']
 assert matches['v24-flashing'] & matches['v24-light-off']
 assert matches['v24-threshold-above'] & matches['v24-light-off']
 assert matches['v24-restored-readings'] & matches['v24-threshold-above']
 serial=(native/'serial.log').read_text(errors='replace');before,after=serial.split('SUPRA_EMULATED_RESTART_OLD_PID_GONE',1)
 expected=b'SUPRA-DISPLAY-21\ncolor=12\nslots=5,7,2,3,4\nwarnings=1,7,6\n'
 assert 'SUPRA_NATIVE_PROFILE_HEX '+expected.hex() in before and 'SUPRA_NATIVE_PROFILE_HEX '+expected.hex() in after
 before_restart=next(s['files'] for s in stages if s['label']=='v24-off-before-restart')
 after_restart=next(s['files'] for s in stages if s['label']=='v24-restored-off')
 assert before_restart==after_restart,'Saved preference bytes changed across restart'
 assert len({s['resident_pid'] for s in stages})==2
 requests=load('diagnostic-requests.json');pids={bytes.fromhex(r['hex'])[3] for r in requests if bytes.fromhex(r['hex'])[2]==1}
 assert pids=={0,32,64,0x5c,0x42},pids
 r=dict(passed=True,geometry=[230,36],destination=[207,55],full_frame_matches=sum(p['full_frame_matches'] for p in proofs),stage_proofs=proofs,
        complete_display_cleanup_changed_pixels=clean,selected_optional_pids=sorted(pids),native_hmi_process_restart=True,hud_supervisor_restart=True,
        installed_target_execution=False,physical_reboot=False,
        scope='Native instrumented callback implementation; seven observed saved files bridged into real host worker; simulated100ms RPM and diagnostic inputs; existing factory lease fixture; unchanged stock paired008 receiver. No latency claim.')
 (d/'analysis.json').write_text(json.dumps(r,indent=2)+'\n');return r

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',default='public21-a');a=p.parse_args()
 result=analyze(a.evidence,a.hmi_run);print(json.dumps({k:v for k,v in result.items() if k!='stage_proofs'},indent=2))
