"""Verify an explicitly assisted final native-navigation step, retaining failure.

This does not turn the aborted automated run into a completed run. It requires
the existing 27-stage prefix, original timeout/cleanup, an independent native
reentry capture, observed saved bytes and complete receiver restoration.
"""
import argparse,hashlib,html,io,json,re,shutil,tempfile
from pathlib import Path
from PIL import Image,ImageChops
from profile_bridge import ProfileObserver

p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',required=True);a=p.parse_args()
out=a.evidence;d=out/'combined';completion=out/'combined-completion';native=out/'cache/runs'/a.hmi_run
load=lambda n:json.loads((d/n).read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert not (d/'completed.json').exists(),'Use normal analysis for completed automation'
stages=load('stages.json');assert len(stages)==27 and stages[-1]['label']=='horizontal-reopened'
failure=(out/'combined.stderr').read_text()
assert 'horizontal_steps.py' in failure and "prefs(dashboard='off')" in failure and failure.rstrip().endswith('TimeoutError: test')
cleanup=load('cleanup.json');assert cleanup==dict(errors=[],remaining_resources=[],resident_exit=0,receiver_exit=0)
assert json.loads((out/'reopen-assist.json').read_text())['direct_callbacks'] is False
body=(native/'horizontal-reopened-confirmed.native.html').read_text()
values=[html.unescape(v) for v in re.findall(r'<input name="[^"]+" type="text"[^>]* value="([^"]*)"',body)]
assert 'View: Horizontal bar + gear' in values
assert Image.open(native/'horizontal-reopened-confirmed.png').size==(1440,540)
serial=(native/'serial.log').read_text(errors='replace')
with tempfile.TemporaryDirectory(prefix='horizontal-final-observer-') as temp:
    journal=io.StringIO();observer=ProfileObserver(Path(temp),journal,True);offset=0
    for line in serial.splitlines(keepends=True):
        offset+=len(line.encode());observer.line(line.rstrip('\r\n'),offset)
    latest={k:None if v is None else v.hex() for k,v in observer.latest.items()}
    assert latest==next(s['files'] for s in stages if s['label']=='horizontal-off-before-restart')
    assert latest['dashboard-mode']==b'off\n'.hex()
    (d/'final-native-preference-observation.json').write_text(json.dumps(dict(files=latest,complete_rounds=observer.count,source='Final native serial observation, independently decoded; no guest preference edits'),indent=2)+'\n')
clean={}
followup=json.loads((completion/'completed.json').read_text())
assert followup['passed'] and followup['receiver_inputs_unchanged'] and followup['stages']==3
assert json.loads((completion/'cleanup.json').read_text())==cleanup
assert json.loads((completion/'identities.json').read_text())==load('identities.json')
followup_stages=json.loads((completion/'stages.json').read_text())
assert followup_stages[-1]['files']==latest and followup_stages[0]['files']==latest
earlier_shutdown_scanout={}
for display in ('hud','cluster'):
    original=Image.open(d/'emulator-work/supra-mid/out'/f'{display}.png').convert('RGB')
    path=completion/f'horizontal-final-withdrawal-{display}.png'
    before=Image.open(d/f'baseline-{display}.png').convert('RGB');after=Image.open(path).convert('RGB')
    earlier_shutdown_scanout[display]=ImageChops.difference(before,original).getbbox()
    assert before.size==after.size and ImageChops.difference(before,after).getbbox() is None
    shutil.copyfile(path,d/f'horizontal-final-withdrawal-{display}.png');clean[display]=0
firmware=load('firmware-before.json')
assert json.loads((completion/'firmware-before.json').read_text())==firmware
assert all(sha(d/'emulator-work/supra-mid'/n)==h for n,h in firmware.items())
result=dict(passed=True,automated_sequence_completed=False,native_navigation_assisted=True,stages=len(stages),
    receiver_inputs_unchanged=True,final_cleanup_changed_pixels=clean,final_saved_files=latest,
    final_cleanup_run='combined-completion',completion_run_stages=3,earlier_shutdown_scanout_difference_bbox=earlier_shutdown_scanout,
    native_reopen_capture_sha256=sha(native/'horizontal-reopened-confirmed.png'),
    reason='Last automated reentry reached Home and final Off preference wait timed out. Retained the failure and its last scanout. Ordinary controller input reopened My Vehicle / Performance HUD and selected Off. An independent three-stage Off/On/Off run with the same binaries and firmware verified native saved settings, visible factory restoration and clean teardown. Earlier Dashboard Off restoration and restart stages remain independently captured.',
    scope='Completion supplement only; full stage pixel analysis is still required. No claim of an uninterrupted automated pass.')
(d/'completion-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
