"""Verify native preference rounds -> actual uploads -> complete receiver pixels."""
import argparse,hashlib,html,json,re
from pathlib import Path
from PIL import Image, ImageChops

p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',default='combined-a');a=p.parse_args()
out=a.evidence; d=out/'combined'; hmi=out/'cache/runs'/a.hmi_run
def read(name):return json.loads((d/name).read_text())
def lines(name):return [json.loads(x) for x in (d/name).read_text().splitlines()]
def image(path):return Image.open(path).convert('RGB')
completion=read('completed.json');assert completion['passed'] and completion['receiver_inputs_unchanged']
assert not read('cleanup.json')['errors'] and not read('cleanup.json')['remaining_resources']
tx=lines('transactions.jsonl');samples=lines('display-samples.jsonl');rounds={x['round']:x for x in lines('preference-bridge.jsonl')}
uploads=[x for x in tx if x['method']==3];assert uploads and all(x['return_code']==0 for x in tx)
stages=read('stages.json');proof=[]
expected={
 '01-default-steady':{255},'02-light-off':{0},'03-light-on':{255},'04-flashing':{30,255},
 '05-steady':{255},'06-threshold-above':{30},'07-threshold-active':{255},
 '09-dashboard-return':{30},'12-restored-light-off':{0},'13-restored-threshold-above':{30},
 '14-restored-rpm-page':{30},'15-restored-flashing':{30,255}}
cleanup={}
for stage in stages:
    label=stage['label'];round=rounds[stage['bridge_round']]
    assert stage['files']=={k:None if v is None else v['hex'] for k,v in round['files'].items()}
    # Allow the normal 100ms reader and native scene transition to consume the
    # newly mirrored files. We assert settled output, not cross-emulator latency.
    candidates=[s for s in samples if stage['start_ns']+1_000_000_000<=s['monotonic_ns']<=stage['end_ns']]
    matched=[]
    for s in candidates:
        prior=[u for u in uploads if u['rgb_sha256']==s['crop_sha256'] and u['monotonic_ns']<=s['monotonic_ns']]
        if prior:
            u=prior[-1];matched.append(dict(sample_ns=s['monotonic_ns'],frame=s['frame'],upload=u['index'],red=s['red'],source_preference_round=u['bridge_round']))
    if label in expected:
        assert matched,('no complete 230x36 correspondence',label)
        # Require matches sourced from the saved values recorded for this stage,
        # not merely pixels matching a much earlier unrelated setting.
        admitted=[]
        def normalized(files):
            defaults={'dashboard-mode':'6f6e0a','shift-light-enabled':'6f6e0a','shift-mode':'7374656164790a','shift-rpm':'363530300a'}
            return {k:defaults[k] if v is None else v['hex'] for k,v in files.items()}
        for m in matched:
            source=rounds[m['source_preference_round']]
            if normalized(source['files'])==normalized(round['files']):admitted.append(m)
        assert admitted,(label,'no correctly sourced full-frame match')
        reds={m['red'] for m in admitted};assert reds==expected[label],(label,reds,expected[label])
        proof.append(dict(stage=label,matching_samples=len(admitted),shift_red=sorted(reds),examples=[next(m for m in admitted if m['red']==v) for v in sorted(reds)]))
    else:
        for display in ('hud','cluster'):
            base=image(d/f'baseline-{display}.png');current=image(d/f'{label}-{display}.png')
            assert base.size==current.size and ImageChops.difference(base,current).getbbox() is None,(label,display)
            cleanup[label+'-'+display]=0
serial=(hmi/'serial.log').read_bytes().decode(errors='replace').replace('\r','')
split=serial.index('SUPRA_EMULATED_RESTART_OLD_PID_GONE')
assert serial.count('SUPRA_NATIVE_RESTART_REQUEST')==1
assert 'focused=1 rpmFocused=0 dashboard=0 enabled=0 flash=1 rpm=6700' in serial[split:]
for value in ('dashboard-mode off','shift-light-enabled off','shift-mode flash','shift-rpm 6700'):
    assert value in serial[:split] and value in serial[split:]
scene=(hmi/'14-restored-rpm-page.native.html').read_text()
values={k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',scene)}
assert values['110007.0.Text']=='6700 RPM' and values['110008.0.Value']=='57'
pids={s['resident_pid'] for s in stages};assert len(pids)==2
before=read('firmware-before.json')
assert len(before)==7 and all(hashlib.sha256((d/'emulator-work/supra-mid'/n).read_bytes()).hexdigest()==h for n,h in before.items())
report=dict(passed=True,geometry=[230,36],destination=[207,55],controls=4,
            exact_matches=proof,complete_display_cleanup_changed_pixels=cleanup,
            hmi_application_restart=True,hud_supervisor_restart=True,full_head_unit_reboot=False,
            restored_preferences=dict(dashboard='off',shift_light='off',shift_mode='flash',rpm=6700),
            receiver_inputs_unchanged=True,transactions=len(tx),uploads=len(uploads),
            boundaries=completion['scope'])
(d/'analysis.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(dict(passed=True,controls=4,stages=len(proof),matched_samples=sum(x['matching_samples'] for x in proof),cleanup=cleanup)))
