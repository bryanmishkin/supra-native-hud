"""Correlate native saved selections, real uploads and complete receiver images."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',default='layouts-a');a=p.parse_args()
d=a.evidence/'combined';hmi=a.evidence/'cache/runs'/a.hmi_run
load=lambda n:json.loads((d/n).read_text())
lines=lambda n:[json.loads(x) for x in (d/n).read_text().splitlines()]
complete=load('completed.json');assert complete['passed'] and complete['receiver_inputs_unchanged']
cleanup=load('cleanup.json');assert not cleanup['errors'] and not cleanup['remaining_resources']
tx=lines('transactions.jsonl');samples=lines('display-samples.jsonl');stages=load('stages.json');rounds={x['round']:x for x in lines('preference-bridge.jsonl')}
uploads=[t for t in tx if t['method']==3];assert all(t['return_code']==0 for t in tx)
def normalized(files):
 defaults={'dashboard-mode':b'on\n','shift-light-enabled':b'on\n','shift-mode':b'steady\n','shift-rpm':b'6500\n','dashboard-style':b'1\n','tach-color':b'0\n'}
 return {k:defaults[k].hex() if v is None else v['hex'] for k,v in files.items()}
proof=[];matches={};clean={};arc={}
for stage in stages:
 name=stage['label'];settings=normalized(rounds[stage['bridge_round']]['files'])
 assert stage['files']=={k:None if v is None else v['hex'] for k,v in rounds[stage['bridge_round']]['files'].items()}
 if name in ('v23-off-before-restart','v23-restored-off','v23-final-withdrawal'):
  for display in ('hud','cluster'):
   b=Image.open(d/f'baseline-{display}.png').convert('RGB');c=Image.open(d/f'{name}-{display}.png').convert('RGB');assert ImageChops.difference(b,c).getbbox() is None;clean[name+'-'+display]=0
  continue
 accepted=[]
 for s in samples:
  if not stage['start_ns']+1_000_000_000<=s['monotonic_ns']<=stage['end_ns']:continue
  prior=[u for u in uploads if u['rgb_sha256']==s['crop_sha256'] and u['monotonic_ns']<=s['monotonic_ns'] and normalized(rounds[u['bridge_round']]['files'])==settings]
  if prior:accepted.append((s,prior[-1]))
 assert accepted,('no full230x36 output from this saved selection',name)
 matches[name]={s['crop_sha256'] for s,u in accepted}
 colors={Image.open(d/'frames'/f"{s['frame']}.png").convert('RGB').getpixel((209,70)) for s,u in accepted};arc[name]=sorted(colors)
 proof.append(dict(stage=name,saved=settings,matches=len(accepted),example=dict(display=accepted[0][0],upload=accepted[0][1])))
assert len({next(iter(matches[n])) for n in ('v23-wave-default','v23-converge','v23-orbit')})==3
assert len({next(iter(matches['v23-color-'+str(c)])) for c in range(6)})==6
assert set(arc['v23-light-off'])=={(205,120,255)}
assert set(arc['v23-light-on'])=={(255,90,0)}
assert set(arc['v23-flashing'])=={(205,120,255),(255,90,0)}
assert set(arc['v23-threshold-above'])=={(205,120,255)}
assert set(arc['v23-threshold-active'])=={(205,120,255),(255,90,0)}
serial=(hmi/'serial.log').read_text(errors='replace');before,after=serial.split('SUPRA_EMULATED_RESTART_OLD_PID_GONE',1)
for value in ('dashboard-style 3','tach-color 5','shift-rpm 6700'):
 assert value in before and value in after,value
assert len({s['resident_pid'] for s in stages})==2
r=dict(passed=True,geometry=[230,36],destination=[207,55],layouts=3,colors=6,complete_frame_matches=sum(x['matches'] for x in proof),stage_proofs=proof,shift_arc_colors=arc,complete_display_cleanup_changed_pixels=clean,native_hmi_process_restart=True,hud_supervisor_restart=True,physical_head_unit_reboot=False,source='Native saved six-file observations mirrored between two isolated emulator filesystems; native controller actions, real host renderer, stock paired008; simulated telemetry.',mockup_provenance='Implemented from saved design descriptions; original remote mockup ZIP was not accessible for pixel-exact reproduction.')
(d/'analysis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('stage_proofs','shift_arc_colors')}))
