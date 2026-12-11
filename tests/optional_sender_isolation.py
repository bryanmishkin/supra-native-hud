"""Real worker/helper, modeled DSI and loopback selected pixels. No vehicle I/O.

The shared service itself is modeled as independently responsive per client.
This proves local send containment, not isolation inside the OEM DSI service.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time
from diagnostic_isolation_worker import rows, wait, alive, V22Server
from rpm_refresh_benchmark import Records, region, crossings_for, stats, clock


def run(a, case, flash, baseline=False):
    root = Path(tempfile.mkdtemp(prefix='optional-'))
    (root/'dsi').mkdir()
    control = root/'control'; control.write_text('normal\n')
    style = root/'style'; style.write_text('1\n')
    display = root/'display'; original = 'SUPRA-DISPLAY-21\ncolor=0\nslots=0,1,2,3,4\n'
    display.write_text(original); display.chmod(0o600)
    data = a.reference.read_bytes()
    reference = {region(data[i*33120:(i+1)*33120],0,11,46,36):6200+i for i in range(470)}
    assert len(reference) == 470
    server = V22Server('gears', root); server.selections=[]; server.processing_delay_ms=0
    # Demand cases change geometry: covered separately from Wave pixel timing.
    if case != 'demand': server.requests=Records(server,reference)
    server.start(); proc=None; child=None
    env = {k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
    env.update(SUPRA_TEST_DSI_DIR=str(root/'dsi'), SUPRA_TEST_DSI_CONTROL=str(control),
               SUPRA_V23_STYLE_FILE=str(style), SUPRA_V24_DISPLAY_FILE=str(display),
               SUPRA_V2_SHIFT_MODE='flash' if flash else 'steady')
    try:
        with (root/'stdout').open('wb') as so, (root/'stderr').open('wb') as se:
            worker = a.control if baseline else a.worker
            proc=subprocess.Popen([str(worker),'--parked-v2-wide-combined-candidate',str(a.profile),
                                   *(['127.0.0.1']*3),'test-only','15',str(root/'journal')],env=env,stdout=so,stderr=se)
            wait(lambda:any(r.get('power_valid') and r.get('torque_valid') for r in rows(root/'journal')))
            mainlog=root/'dsi'/f'{proc.pid}.jsonl'
            if not baseline:
                wait(lambda:len(list((root/'dsi').glob('*.jsonl')))==2)
                child=next(int(p.stem) for p in (root/'dsi').glob('*.jsonl') if int(p.stem)!=proc.pid)
            optional=mainlog if baseline else root/'dsi'/f'{child}.jsonl'
            start=clock()
            if case=='demand':
                coverage=[]
                for view in range(1,9):
                    style.write_text(f'{view}\n');time.sleep(.25);begin=clock();time.sleep(.3)
                    requests=[r for r in rows(optional) if r['event']=='request' and r['at_ms']>=begin]
                    assert all(r['function']!=0xcd0 for r in requests)
                    if view>=4: assert not requests,(view,requests)
                    coverage.append(dict(view=view,sport_requests=len(requests)))
                style.write_text('1\n'); display.write_text(original.replace('0,1,2,3,4','0,1,4,5,6'))
                time.sleep(.25);begin=clock();time.sleep(1.1)
                assert not [r for r in rows(optional) if r['event']=='request' and r['at_ms']>=begin]
                display.write_text(original);enabled=clock()
                wait(lambda:any(r['event']=='request' and r['at_ms']>=enabled for r in rows(optional)),2)
                wait(lambda:any(r.get('power_valid') for r in rows(root/'journal')[-40:]),2)
            else:
                control.write_text(case+'\n')
                witness='diagnostic_request' if case=='block-diagnostic' else 'blocked_sport' if case.startswith('block-') else 'request'
                wait(lambda:any(r['event']==witness and r['at_ms']>=start for r in rows(optional)),2)
                if baseline and case!='normal':
                    proc.wait(timeout=3)
                    result=rows(root/'stdout')[-1]
                    assert proc.returncode==2 and result['reason']=='rpm_transport:factory feed stale',result
                    assert result['cleanup_verified'] and not server.resources and not server.errors
                    return dict(case=case,baseline=True,stale_exit_reproduced=True,cleanup=True)
                time.sleep(2.2)
                assert proc.poll() is None,rows(root/'stdout')
                tail=[r for r in rows(root/'journal') if 'factory_sport' in r][-10:]
                assert tail
                if case!='normal': assert not any(r['power_valid'] or r['torque_valid'] for r in tail),tail
                else: assert any(r['power_valid'] and r['torque_valid'] for r in tail),tail
                if case=='drop-sport':
                    # Hidden/reselected fields must not duplicate unanswered Gets.
                    display.write_text(original.replace('0,1,2,3,4','0,1,4,5,6'));time.sleep(.25);display.write_text(original);time.sleep(.3)
                    sent=[r for r in rows(optional) if r['event']=='request' and r['at_ms']>=start]
                    assert all(sum(r['function']==f for r in sent)<=1 for f in (0xc1f,0xc7a,0xc7b)),sent
                else:
                    control.write_text('normal\n')
                    wait(lambda:any(r.get('power_valid') and r.get('torque_valid') for r in rows(root/'journal')[-40:]),3)
                time.sleep(.8)
            proc.terminate();proc.wait(timeout=4)
        result=rows(root/'stdout')[-1]
        assert proc.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,result
        assert (not child or not alive(child)) and server.connections==0
        main=rows(mainlog); helper=rows(optional)
        if not baseline:
            assert all(r['function']==0xcd0 for r in main if r['event']=='request')
            assert not any('diagnostic' in r['event'] for r in main)
            assert all(r['function']!=0xcd0 for r in helper if r['event']=='request')
        assert len(list((root/'dsi').glob('*.jsonl')))==(1 if baseline else 2)
        if case=='demand':return dict(case=case,coverage=coverage,hidden_fields_zero_gets=True,resume=True,cleanup=True)
        journal=rows(root/'journal');selected=[r for r in journal if r.get('frame_selected')]
        assert len(server.selections)==len(selected)+1,(len(server.selections),len(selected))
        replies=[r for r in main if r['event']=='reply' and r['function']==0xcd0]
        correlated=[]
        for pixel,entry in zip(server.selections[1:],selected):
            matches=[r for r in replies if r['sample_ms']==entry['sample_ms'] and r['rpm']==pixel['rpm']]
            assert len(matches)==1,(pixel,entry,matches)
            source=matches[0]
            assert source['source_ms']<=source['received_ms']<=pixel['at_ms']<=entry['ack_ms']+2
            assert not pixel['shift_on'] or pixel['rpm']>=6500
            if not flash:assert pixel['shift_on']==(pixel['rpm']>=6500)
            correlated.append(dict(pixel,source_ms=source['source_ms'],sample_ms=source['sample_ms']))
        windows=crossings_for(correlated,main[0]['at_ms'],server.selections[-1]['at_ms'])
        assert len(windows)>=3 and all(not w['missed'] and w['first_frame_on'] for w in windows),windows
        timing=stats([w['latency_ms'] for w in windows])
        source_age=stats([r['at_ms']-r['source_ms'] for r in correlated])
        receipt_age=stats([r['at_ms']-r['sample_ms'] for r in correlated])
        gaps=stats([b['received_ms']-a['received_ms'] for a,b in zip(replies,replies[1:])])
        row=dict(case=case,flash=flash,baseline=baseline,frames=len(correlated),crossings=len(windows),
                 shift_crossing_ms=timing,source_age_at_selection_ms=source_age,receipt_to_selection_ms=receipt_age,
                 rpm_receipt_gaps_ms=gaps,cleanup=True,missed_cues=0,first_frame_off=0,
                 target_pass=timing['p95']<=25 and timing['max']<=50 and source_age['max']<=50)
        (root/'correlated.json').write_text(json.dumps(correlated,indent=2))
        (root/'crossings.json').write_text(json.dumps(windows,indent=2))
        (root/'result.json').write_text(json.dumps(row,indent=2))
        assert row['target_pass'],row
        return row
    finally:
        if proc and proc.poll() is None:proc.kill();proc.wait()
        if child and alive(child):os.kill(child,signal.SIGKILL)
        server.close()
        (root/'selections.json').write_text(json.dumps(server.selections,indent=2))
        shutil.copytree(root,a.out/f'{case}-{int(flash)}-{int(baseline)}',ignore=shutil.ignore_patterns('*.handoff'))
        shutil.rmtree(root)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('worker','control','profile','reference','out'):p.add_argument('--'+k,type=lambda x:Path(x).resolve(),required=True)
    p.add_argument('--cases',nargs='+',default=['normal','block-units','block-scales','block-values','block-diagnostic','drop-sport','demand'])
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);summary=[]
    for case in a.cases:
        for baseline,flash in ([(True,False),(True,True),(False,False),(False,True)] if case=='normal' else [(True,False),(False,False),(False,True)] if case.startswith('block-') else [(False,False)]):
            row=run(a,case,flash,baseline);summary.append(row)
            (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(row),flush=True)
