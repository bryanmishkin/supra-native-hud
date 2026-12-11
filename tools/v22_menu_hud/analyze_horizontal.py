"""Require native menu saves, complete receiver pixels and known fixture states."""
import argparse, hashlib, json, subprocess
from pathlib import Path
from PIL import Image, ImageChops
from profile_bridge import decode_minimal, decode_profile


def analyze(evidence, run_name, expected):
    d=evidence/'combined';native=evidence/'cache/runs'/run_name
    load=lambda n:json.loads((d/n).read_text())
    rows=lambda n:[json.loads(x) for x in (d/n).read_text().splitlines()]
    complete=load('completed.json' if (d/'completed.json').exists() else 'completion-verification.json');cleanup=load('cleanup.json')
    assert complete['passed'] and complete['receiver_inputs_unchanged']
    assert not cleanup['errors'] and not cleanup['remaining_resources']
    if complete.get('native_navigation_assisted'):
        for display in ('hud','cluster'):
            before=Image.open(d/f'baseline-{display}.png').convert('RGB');after=Image.open(d/f'horizontal-final-withdrawal-{display}.png').convert('RGB')
            assert ImageChops.difference(before,after).getbbox() is None
    tx=rows('transactions.jsonl');samples=rows('display-samples.jsonl');stages=load('stages.json')
    bylabel={s['label']:s for s in stages};rounds={r['round']:r for r in rows('preference-bridge.jsonl')}
    uploads=[r for r in tx if r['method']==3];telemetry=rows('simulated-rpm-gear.jsonl')
    assert all(r['return_code']==0 for r in tx)
    saved=lambda r:{n:None if v is None else v['hex'] for n,v in rounds[r]['files'].items()}
    raw_gears={0x0c:0,0xc0:-1,0x81:1,0x82:2,0x84:3,0x88:4,0x90:5,0xa0:6,0xff:-999}
    proofs=[];clean={};phase_sets={};reference_dir=d/'reference-pixels';reference_dir.mkdir(exist_ok=True)
    baseline_hud=Image.open(d/'baseline-hud.png').convert('RGB')
    for stage in stages:
        label=stage['label'];files=stage['files'];assert files==saved(stage['bridge_round'])
        if label in ('horizontal-off-before-restart','horizontal-restored-off','horizontal-final-withdrawal'):
            for display in ('hud','cluster'):
                before=Image.open(d/f'baseline-{display}.png').convert('RGB')
                after=Image.open(d/f'{label}-{display}.png').convert('RGB')
                assert before.size==after.size and ImageChops.difference(before,after).getbbox() is None,(label,display)
                clean[label+'-'+display]=0
            continue
        assert files['dashboard-style']==b'9\n'.hex()
        def value(name,default):return bytes.fromhex(files[name]) if files[name] else default
        mini=decode_minimal(value('minimal-display',b'SUPRA-MINIMAL-1\nbrightness=100\ncolors=7,1,4\nlimit_mph=70\nhalf_ms=500\npulses=2\n'))
        profile=decode_profile(value('display-profile-v21',b'SUPRA-DISPLAY-21\ncolor=0\nslots=0,1,2,3,4\nwarnings=4,7,6\n'))
        fixture=[t for t in telemetry if t['monotonic_ns']<=stage['start_ns']][-1]
        gear=raw_gears[fixture['gear_raw']];threshold=int(value('shift-rpm',b'6500'))
        lit=value('shift-light-enabled',b'on\n')==b'on\n' and fixture['rpm']>=threshold
        flash=value('shift-mode',b'steady\n')==b'flash\n'
        phases=(0,1) if lit and flash else (int(lit),)
        expected_hashes={}
        for phase in phases:
            target=reference_dir/f'{label}-{phase}.rgb'
            args=[fixture['rpm'],gear,phase,mini['brightness'],mini['cueColor'],profile['color'],*profile['warnings'],threshold]
            subprocess.run([str(expected),str(target),*map(str,args)],check=True)
            expected_hashes[hashlib.sha256(target.read_bytes()).hexdigest()]=phase
        scanout=Image.open(d/f'{label}-hud.png').convert('RGB')
        assert scanout.size==(480,240)
        outside=ImageChops.difference(scanout,baseline_hud)
        outside.paste((0,0,0),(207,55,437,91))
        assert outside.getbbox() is None,('Changed pixels outside custom HUD region',label)
        shot_hash=hashlib.sha256(scanout.crop((207,55,437,91)).tobytes()).hexdigest()
        assert shot_hash in expected_hashes,('Stage screenshot differs from fixture expectation',label)
        accepted=[]
        for sample in samples:
            if not stage['start_ns']+500_000_000<=sample['monotonic_ns']<=stage['end_ns']:continue
            if sample['crop_sha256'] not in expected_hashes:continue
            prior=[u for u in uploads if u['rgb_sha256']==sample['crop_sha256'] and u['monotonic_ns']<=sample['monotonic_ns'] and saved(u['bridge_round'])==files]
            if prior:accepted.append((sample,prior[-1]))
        assert accepted,('No complete 230x36 native/fixture/upload match',label,fixture,mini,profile)
        observed={expected_hashes[s['crop_sha256']] for s,u in accepted};assert observed==set(phases),(label,observed,phases)
        phase_sets[label]=sorted(observed)
        proofs.append(dict(stage=label,files=files,fixture=fixture,gear=gear,expected_cue_phases=sorted(phases),matches=len(accepted),example=dict(display=accepted[0][0],upload=accepted[0][1])))
    assert {p['gear'] for p in proofs if p['stage'].startswith('horizontal-gear-')}==set(raw_gears.values())
    before=bylabel['horizontal-off-before-restart']['files'];after=bylabel['horizontal-restored-off']['files'];assert before==after
    assert before['dashboard-style']==b'9\n'.hex() and before['shift-rpm']==b'6700\n'.hex()
    assert before['shift-mode']==b'flash\n'.hex() and before['shift-light-enabled']==b'on\n'.hex()
    mini=decode_minimal(bytes.fromhex(before['minimal-display']));assert mini['brightness']==85 and mini['cueColor']==6
    assert decode_profile(bytes.fromhex(before['display-profile-v21']))['color']==1
    serial=(native/'serial.log').read_text(errors='replace');pre,post=serial.split('SUPRA_EMULATED_RESTART_OLD_PID_GONE',1)
    for part in (pre,post):assert 'SUPRA_NATIVE_MINIMAL_HEX '+before['minimal-display'] in part
    assert len({s['resident_pid'] for s in stages})==2
    result=dict(passed=True,geometry=[230,36],destination=[207,55],full_frame_matches=sum(p['matches'] for p in proofs),stages=proofs,
        cue_phases=phase_sets,complete_display_cleanup_changed_pixels=clean,native_hmi_process_restart=True,hud_supervisor_restart=True,
        all_eight_preference_states_retained=True,saved_files_retained=sum(v is not None for v in before.values()),receiver_inputs_unchanged=True,
        hud_outside_custom_region_changed_pixels=0,
        automated_sequence_completed=complete.get('automated_sequence_completed',True),native_navigation_assisted=complete.get('native_navigation_assisted',False),
        scope='Instrumented native QNX menu callbacks and unchanged paired008 receiver; eight observed preference files bridged to real host worker/supervisor; simulated RPM, diagnostics and factory lease. No target worker execution, physical reboot, installation or latency claim.')
    (d/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence',type=Path);p.add_argument('--hmi-run',required=True);p.add_argument('--expected',type=Path,required=True)
    a=p.parse_args();result=analyze(a.evidence,a.hmi_run,a.expected);print(json.dumps({k:v for k,v in result.items() if k!='stages'},indent=2))
