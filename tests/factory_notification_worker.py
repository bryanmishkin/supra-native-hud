"""Actual host worker/feed, modeled notification producer, loopback renderer.

No accepted native subscription, ECU clock, QNX execution or physical rendering
is implied. Cases are serial and retain failures as well as successful outputs.
"""
import argparse,json,os,subprocess,tempfile,shutil,time
from pathlib import Path
from v22_integration import V22Server

def rows(p):
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []

def run(a):
    a.out.mkdir(parents=True,exist_ok=False);summary=[]
    cases=('notifications-10ms-blocked-send','notifications-100ms-blocked-send',
           'notifications-silence','notifications-fresh-process','polling-hidden-sport','polling-view-switch')
    for case in cases:
        root=Path(tempfile.mkdtemp(prefix='feed-align-'));server=V22Server('gears',root);server.start()
        p=None
        try:
            env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
            env.update(SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'),SUPRA_V23_STYLE_FILE=str(root/'style'))
            (root/'style').write_text('4\n' if case=='polling-hidden-sport' else '1\n')
            worker=a.poll_worker if case.startswith('polling') else a.worker
            period=100 if '100ms' in case else 10
            env['SUPRA_TEST_NOTIFICATION_PERIOD_MS']=str(period)
            if 'blocked-send' in case:env['SUPRA_TEST_NOTIFICATION_BLOCK_MS']='650'
            if case=='notifications-silence':env['SUPRA_TEST_SOURCE_STOP_MS']='650'
            p=subprocess.Popen([str(worker),'--parked-v2-wide-combined-candidate',str(a.profile),
                *(['127.0.0.1']*3),'test-only','2',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            switched=[]
            if case=='polling-view-switch':
                time.sleep(.55);(root/'style').write_text('4\n');switched.append(time.clock_gettime(time.CLOCK_MONOTONIC)*1000)
                time.sleep(.75);(root/'style').write_text('1\n');switched.append(time.clock_gettime(time.CLOCK_MONOTONIC)*1000)
            stdout,stderr=p.communicate(timeout=7);(root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr)
            result=json.loads(stdout);data=rows(root/'journal');dsi=rows(root/'dsi.jsonl')
            assert result['cleanup_verified'] and not server.resources and not server.errors,(case,result,stderr,server.errors)
            silent=case=='notifications-silence'
            assert p.returncode==(2 if silent else 0),(case,result,stderr)
            if silent:assert result['reason']=='rpm_transport:factory feed stale'
            else:assert result['frames']>=3,(case,result) # Unchanged Ramp pixels legitimately suppress uploads.
            age=[r['snapshot_ms']-r['latest_sample_ms'] for r in data if r.get('rpm_exit_state') and r['latest_sample_valid']]
            sampled=[r for r in data if 'rpm' in r and 'sample_ms' in r]
            receipts=[r['sample_ms'] for r in sampled]
            max_gap=max((b-a for a,b in zip(receipts,receipts[1:])),default=0)
            gets=[r for r in dsi if r['event']=='request']
            if not case.startswith('polling'):assert not gets
            if case=='polling-hidden-sport':assert gets and all(r['function']==0xcd0 for r in gets)
            if switched:
                assert any(r['function']==0xc7b and r['at_ms']<switched[0] for r in gets)
                assert sum(r['function']==0xcd0 and switched[0]+150<r['at_ms']<switched[1] for r in gets)>20
                assert not [r for r in gets if r['function']!=0xcd0 and switched[0]+150<r['at_ms']<switched[1]]
                assert any(r['function']==0xc7b and r['at_ms']>switched[1]+100 for r in gets)
            if 'blocked-send' in case:
                start=next(r['at_ms'] for r in dsi if r['event']=='optional_send_block_start')
                end=next(r['at_ms'] for r in dsi if r['event']=='optional_send_block_end')
                during=[r for r in data if r.get('frame_selected') and start<r.get('ack_ms',0)<end]
                assert end-start>=650 and len(during)>=2,(case,start,end,during)
                # The worker consumes changing source samples while optional
                # sending is blocked. The source thread is an explicit fixture.
                assert sum(start<r['sample_ms']<end for r in sampled)>=3
                assert max_gap<period+60,(case,max_gap)
            summary.append(dict(case=case,result=result,max_consumed_receipt_gap_ms=max_gap,
                rpm_gets=sum(r['function']==0xcd0 for r in gets),sport_gets=sum(r['function']==0xc7b for r in gets),
                exit_receipt_ages_ms=age,view_switch_ms=switched))
            print(case,'passed',flush=True)
        finally:
            if p is not None and p.poll() is None:p.kill();p.wait()
            server.close();(root/'server.json').write_text(json.dumps(dict(uploads=server.uploads,resources=list(server.resources),errors=server.errors)))
            shutil.copytree(root,a.out/case);shutil.rmtree(root)
            (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('worker','poll-worker','profile','out'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
    run(p.parse_args())
