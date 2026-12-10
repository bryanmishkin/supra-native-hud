"""Correlate native saved settings, worker uploads and complete stock receiver pixels."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageChops
from profile_bridge import decode_minimal

def analyze(evidence,run_name):
 d=evidence/'combined';native=evidence/'cache/runs'/run_name
 load=lambda n:json.loads((d/n).read_text())
 rows=lambda n:[json.loads(x) for x in (d/n).read_text().splitlines()]
 complete=load('completed.json');cleanup=load('cleanup.json')
 assert complete['passed'] and complete['receiver_inputs_unchanged']
 assert not cleanup['errors'] and not cleanup['remaining_resources']
 tx=rows('transactions.jsonl');samples=rows('display-samples.jsonl');stages=load('stages.json');bylabel={s['label']:s for s in stages}
 rounds={r['round']:r for r in rows('preference-bridge.jsonl')};uploads=[r for r in tx if r['method']==3]
 assert all(r['return_code']==0 for r in tx)
 def saved(r):return {n:None if v is None else v['hex'] for n,v in rounds[r]['files'].items()}
 proofs=[];matches={};clean={}
 for s in stages:
  label=s['label'];assert s['files']==saved(s['bridge_round'])
  if label in ('minimal-off-before-restart','minimal-restored-off','minimal-final-withdrawal'):
   for display in ('hud','cluster'):
    before=Image.open(d/f'baseline-{display}.png').convert('RGB');after=Image.open(d/f'{label}-{display}.png').convert('RGB')
    assert before.size==after.size and ImageChops.difference(before,after).getbbox() is None,(label,display)
    clean[label+'-'+display]=0
   continue
  accepted=[]
  for sample in samples:
   if not s['start_ns']+500_000_000<=sample['monotonic_ns']<=s['end_ns']:continue
   prior=[u for u in uploads if u['rgb_sha256']==sample['crop_sha256'] and u['monotonic_ns']<=sample['monotonic_ns'] and saved(u['bridge_round'])==s['files']]
   if prior:accepted.append((sample,prior[-1]))
  assert accepted,('No complete230x36 observed saved-state match',label)
  matches[label]={x['crop_sha256'] for x,u in accepted}
  proofs.append(dict(stage=label,files=s['files'],matches=len(accepted),example=dict(display=accepted[0][0],upload=accepted[0][1])))
 for a,b in [('minimal-full-default','minimal-shift-only'),('minimal-shift-only','minimal-ramp'),('minimal-ramp','minimal-speed'),('minimal-speed','minimal-alert-crossing'),('minimal-ramp-custom','minimal-ramp-cue-off')]:
  assert matches[a].isdisjoint(matches[b]),('No distinct rendered modes',a,b)
 assert matches['minimal-ramp-flash'] & matches['minimal-ramp-custom']
 assert matches['minimal-ramp-flash'] & matches['minimal-ramp-cue-off']
 for label in ('minimal-alert-crossing','minimal-alert-red','minimal-alert-slower-three-pulses'):
  assert len(matches[label])>=2,('No visible color alternation',label)
 assert matches['minimal-restored-ramp'] & matches['minimal-ramp-custom']
 assert matches['minimal-back-to-full'] & matches['minimal-full-default']
 first=bylabel['minimal-off-before-restart']['files'];second=bylabel['minimal-restored-off']['files'];assert first==second
 expected=b'SUPRA-MINIMAL-1\nbrightness=75\ncolors=6,12,6\nlimit_mph=75\nhalf_ms=1000\npulses=3\n'
 assert first['minimal-display']==expected.hex() and first['dashboard-style']==b'6\n'.hex()
 serial=(native/'serial.log').read_text(errors='replace');before,after=serial.split('SUPRA_EMULATED_RESTART_OLD_PID_GONE',1)
 assert 'SUPRA_NATIVE_MINIMAL_HEX '+expected.hex() in before and 'SUPRA_NATIVE_MINIMAL_HEX '+expected.hex() in after
 assert len({s['resident_pid'] for s in stages})==2
 for s in stages:assert s['files']['display-profile-v21']==bylabel['minimal-full-default']['files']['display-profile-v21']
 result=dict(passed=True,geometry=[230,36],destination=[207,55],full_frame_matches=sum(p['matches'] for p in proofs),stages=proofs,
  complete_display_cleanup_changed_pixels=clean,native_hmi_process_restart=True,hud_supervisor_restart=True,all_eight_saved_files_retained=True,
  minimal_settings=decode_minimal(expected),full_dashboard_profile_unchanged=True,receiver_inputs_unchanged=True,
  scope='Native instrumented menu callbacks; eight observed saved files bridged unchanged into real host worker/supervisor; simulated RPM/speed/factory diagnostics and lease; unchanged stock paired008 receiver. No physical reboot, target worker execution or latency claim.')
 (d/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',default='minimal-a');a=p.parse_args();r=analyze(a.evidence,a.hmi_run);print(json.dumps({k:v for k,v in r.items() if k!='stages'},indent=2))
