#!/usr/bin/env python3
"""Actual worker preference changes at modeled DSI/display boundaries, offline."""
import argparse, hashlib, json, os, shutil, signal, subprocess, tempfile, time
from pathlib import Path
from v22_integration import V22Server

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('worker','profile','out'):p.add_argument('--'+name,type=lambda x:Path(x).resolve(),required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    root=Path(tempfile.mkdtemp(prefix='sport-demand-'));server=V22Server('gears',root);proc=None
    report={'scope':__doc__,'worker_sha256':hashlib.sha256(a.worker.read_bytes()).hexdigest(),'phases':[]}
    try:
        style=root/'style';style.write_text('5\n')
        profile=root/'fields';saved=b'SUPRA-DISPLAY-21\ncolor=12\nslots=0,1,2,3,4\nwarnings=4,7,6\n';profile.write_bytes(saved)
        env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
        env.update(SUPRA_V23_STYLE_FILE=str(style),SUPRA_V24_DISPLAY_FILE=str(profile),SUPRA_TEST_DSI_LOG=str(root/'dsi.jsonl'))
        cmd=[str(a.worker),'--parked-v2-wide-combined-candidate',str(a.profile),*(['127.0.0.1']*3),'test-only','15',str(root/'journal')]
        server.start();proc=subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        for selected in (5,1,6,1,5):
            style.write_text(str(selected)+'\n');time.sleep(.45)
            # Match the production feed's CLOCK_MONOTONIC epoch on macOS.
            begin=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6;time.sleep(.8);end=time.clock_gettime_ns(time.CLOCK_MONOTONIC)/1e6
            assert proc.poll() is None
            events=[json.loads(l) for l in (root/'dsi.jsonl').read_text().splitlines()]
            requests=[e for e in events if e['event']=='request' and begin<=e['at_ms']<=end]
            rpm=[e for e in requests if e['function']==0xcd0]
            sport=[e for e in requests if e['function'] in (0xc1f,0xc7a,0xc7b)]
            assert len(rpm)>25
            assert bool(sport)==(selected==1),(selected,len(sport))
            assert profile.read_bytes()==saved
            report['phases'].append(dict(style=selected,rpm_requests=len(rpm),sport_requests=len(sport),saved_fields_unchanged=True))
        proc.send_signal(signal.SIGTERM);stdout,stderr=proc.communicate(timeout=5)
        (root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr)
        outcome=json.loads(stdout);assert proc.returncode==0 and outcome['cleanup_verified'] and not server.resources and not server.errors
        report.update(cleanup=True,passed=True,outcome=outcome)
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.communicate(timeout=3)
        server.close();shutil.copytree(root,a.out/'raw',ignore=shutil.ignore_patterns('*.handoff'));shutil.rmtree(root)
        (a.out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
