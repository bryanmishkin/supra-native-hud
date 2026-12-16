#!/usr/bin/env python3
"""Real observer/guardian processes; DSI fixture only. No interface is opened."""
import argparse,json,os,signal,subprocess,time,uuid,hashlib,select
from pathlib import Path
from decode import inspect

def wait(fn,seconds=8):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        if fn():return
        time.sleep(.03)
    raise AssertionError('wait expired')

def run(a):
    a.out.mkdir(parents=True);results=[]
    def one(name,fixture='normal',seconds=1,budget=524288,extra=None):
        root=a.out/name;root.mkdir(mode=0o700);run=uuid.uuid4().hex
        env={k:v for k,v in os.environ.items() if not k.startswith('LIFECYCLE_')};env['LIFECYCLE_FIXTURE']=fixture;env.update(extra or {})
        cmd=[str(a.binary),'--record',str(root),run,str(seconds),str(budget),'8388608']
        start=time.monotonic();p=subprocess.run(cmd,env=env,capture_output=True,timeout=seconds+12)
        parsed=inspect(root/run);(root/'decoded.json').write_text(json.dumps(parsed,indent=2));(root/'command.json').write_text(json.dumps(dict(command=cmd,fixture=fixture,extra=extra,returncode=p.returncode,elapsed=time.monotonic()-start,stderr=p.stderr.decode()),indent=2))
        return root,run,p,parsed
    for name,fixture,seconds in [('normal','normal',1),('malformed','malformed',1),('no-attach','no-attach',21),('blocked-subscribe','blocked-subscribe',1),('open-failure','open-fail',1),('child-crash','child-crash',2)]:
        root,run,p,d=one(name,fixture,seconds)
        assert d['local_process_completion_verified'],d
        if name=='normal':assert p.returncode==0 and len(d['states'])==8 and d['recording_lossless_at_exposed_boundary'] and d['application_after_shutdown_named_state_observed']
        if name=='malformed':assert d['completion']['invalid_notifications']==4 and d['completion']['payloads_truncated']==1 and not d['recording_lossless_at_exposed_boundary']
        if name in ('no-attach','blocked-subscribe','open-failure'):assert not d['subscription_witness']
        if name=='no-attach':assert d['completion']['reason']=='no_valid_notification' and p.returncode==3
        if name=='child-crash':assert p.returncode==3 and d['completion']['reason']=='child_exit'
        results.append(dict(case=name,passed=True,completion=d['completion']))
    for name,extra in [('short-writes',{'LIFECYCLE_WRITE_FAULT':'short'}),('write-failure',{'LIFECYCLE_WRITE_FAULT':'fail'}),('reserve-failure',{'LIFECYCLE_SPACE_FAULT':'1'})]:
        root,run,p,d=one(name,extra=extra)
        if name=='short-writes':assert p.returncode==0 and d['recording_lossless_at_exposed_boundary']
        else:assert p.returncode==3 and (not d['recording_lossless_at_exposed_boundary'])
        results.append(dict(case=name,passed=True,completion=d['completion']))
    root,run,p,d=one('flood','flood',3,16384);assert p.returncode==3 and d['completion']['reason']=='output_limit_or_error'
    assert sum(p.stat().st_size for p in (root/run).iterdir() if p.is_file())<=16384
    results.append(dict(case='bounded-flood',passed=True,completion=d['completion']))
    # Background launch is independent of its launcher; duplicate ownership and stale run refuse.
    root=a.out/'launch';root.mkdir(mode=0o700);run=uuid.uuid4().hex
    cmd=[str(a.binary),'--launch',str(root),run,'8','524288','8388608'];readfd,writefd=os.pipe();p=subprocess.run(cmd,capture_output=True,timeout=6,pass_fds=(writefd,));os.close(writefd);assert select.select([readfd],[],[],1)[0] and os.read(readfd,1)==b'', 'inherited descriptor retained';os.close(readfd);assert p.returncode==0 and p.stdout.startswith(('LAUNCHED '+run+' ').encode())
    wait(lambda:(root/run/'events.jsonl').stat().st_size>1000)
    assert subprocess.run([str(a.binary),'--check-idle',str(root)],capture_output=True).returncode==73
    other=uuid.uuid4().hex;second=subprocess.run([str(a.binary),'--record',str(root),other,'1','524288','8388608'],capture_output=True);assert second.returncode==73 and not (root/other).exists()
    stopped=subprocess.run([str(a.binary),'--stop',str(root),run],capture_output=True);assert stopped.returncode==0
    wait(lambda:(root/run/'summary.json').stat().st_size>0);d=inspect(root/run);assert d['completion']['reason']=='requested_stop' and d['local_process_completion_verified']
    wait(lambda:subprocess.run([str(a.binary),'--check-idle',str(root)],capture_output=True).returncode==0)
    before={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (root/run).iterdir()}
    stale=subprocess.run([str(a.binary),'--record',str(root),run,'1','524288','8388608'],capture_output=True);assert stale.returncode==74
    assert before=={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (root/run).iterdir()}
    results.append(dict(case='background-stop-ownership-no-overwrite',passed=True,completion=d['completion']))
    # Abrupt process-group death preserves flushed original lines and leaves no false completion.
    root=a.out/'abrupt';root.mkdir(mode=0o700);run=uuid.uuid4().hex
    p=subprocess.Popen([str(a.binary),'--record',str(root),run,'8','524288','8388608'],start_new_session=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    wait(lambda:(root/run/'events.jsonl').exists() and (root/run/'events.jsonl').stat().st_size>1000)
    os.killpg(p.pid,signal.SIGKILL);p.wait();d=inspect(root/run);assert d['states'] and not d['local_process_completion_verified']
    results.append(dict(case='abrupt-stop-keeps-evidence',passed=True,events=d['events']))
    # Guardian failure cannot leave its child subscribed indefinitely: independent child alarm.
    root=a.out/'guardian-loss';root.mkdir(mode=0o700);run=uuid.uuid4().hex
    p=subprocess.Popen([str(a.binary),'--record',str(root),run,'1','524288','8388608'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    wait(lambda:(root/run/'identity.json').exists() and (root/run/'identity.json').stat().st_size>0)
    ident=json.loads((root/run/'identity.json').read_text());child=ident['child_pid']
    p.kill();p.wait()
    def child_gone():
        r=subprocess.run(['ps','-p',str(child),'-o','stat='],capture_output=True,text=True)
        return r.returncode!=0 or not r.stdout.strip() or r.stdout.strip().startswith('Z')
    wait(child_gone,8);d=inspect(root/run);assert not d['local_process_completion_verified']
    results.append(dict(case='guardian-loss-child-deadline',passed=True,completion_missing=True))
    # Validate exact private path ownership and parser refusal without any DSI opening.
    bad=a.out/'public';bad.mkdir(mode=0o755);os.chmod(bad,0o755)
    p=subprocess.run([str(a.binary),'--record',str(bad),uuid.uuid4().hex,'1','524288','8388608'],capture_output=True);assert p.returncode==65
    link=a.out/'link';link.symlink_to(root,target_is_directory=True)
    p=subprocess.run([str(a.binary),'--record',str(link),uuid.uuid4().hex,'1','524288','8388608'],capture_output=True);assert p.returncode==65
    p=subprocess.run([str(a.binary),'--record',str(root),'not-a-run','1','524288','8388608'],capture_output=True);assert p.returncode==64
    results.append(dict(case='unsafe-path-and-invalid-run-refused',passed=True))
    (a.out/'summary.json').write_text(json.dumps(dict(cases=results,all_passed=True,scope='host process and filesystem controls; DSI fixture; no vehicle or real service'),indent=2));print(json.dumps({'passed':len(results)}))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--binary',type=lambda x:Path(x).resolve(),required=True);p.add_argument('--out',type=lambda x:Path(x).resolve(),required=True);a=p.parse_args();run(a)
