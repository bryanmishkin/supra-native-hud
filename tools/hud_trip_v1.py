#!/usr/bin/env python3
"""Current V1 capture, cooperative pause and return checks. Offline by default.
Never installs, stages, edits tokens, restarts or starts a worker.
"""
import argparse
import json
import time
from pathlib import Path
from run_v1_validation import Remote
from run_v2_validation import rpm_progress, require_rpm_advance
from verify_current_v1_test_baseline import contract, verify

ROOT='/var/opt/supra-hud/v1'
STATE='/tmp/supra-hud-v1'
QUIET="test ! -e /tmp/supra-hud-v1/factory.sock && test ! -e /tmp/supra-hud-v1/active.jsonl.handoff"
STOP=ROOT+'/'+'supra-resident-qnx --stop '+STATE

def execute(remote,phase,output,closed=False,visible=False,sleep=time.sleep):
    if phase=='pause' and not closed:raise ValueError('Current closed navigation/radio confirmation required')
    if phase=='verify-return' and not visible:raise ValueError('Owner restart and visible updating V1 confirmation required')
    output.mkdir(parents=True,exist_ok=False)
    number=0
    def run(command,optional=False):
        nonlocal number
        result=remote.run(command,timeout=8);number+=1
        (output/f'{number:03d}.stdout').write_bytes(result.stdout)
        (output/f'{number:03d}.stderr').write_bytes(result.stderr)
        with (output/'commands.jsonl').open('a') as f:
            f.write(json.dumps(dict(command=command,returncode=result.returncode,index=number))+'\n')
        if result.returncode and not optional:raise RuntimeError('V1 check failed; command evidence retained')
        return result
    def read(path):return run('cat '+path).stdout
    def quiet():
        if read(STATE+'/resident.status')!=b'STOPPED\n':raise ValueError('V1 not STOPPED')
        run(QUIET)
    def healthy():
        health=json.loads(read(STATE+'/acceptance.json'))
        if health.get('quarantined') or health.get('worker_running') is not True:raise ValueError('V1 not healthy/running')
    try:
        if b'QNX hu-omap 6.5.0' not in run('uname -a').stdout:raise ValueError('Wrong target')
        capture=output/'files';capture.mkdir()
        for name,path in contract()[1].items():(capture/name).write_bytes(read(path))
        rows=verify(capture)  # Includes the 19 November corrected supervisor.
        for name in ['acceptance.json','worker.result','resident.status','heartbeat','active.jsonl','previous.jsonl']:
            r=run('cat '+STATE+'/'+name,optional=True);(output/name).write_bytes(r.stdout)
        for name in ['fault-first.json']+[f'fault-recent-{i}.json' for i in range(4)]:
            r=run('cat '+ROOT+'/'+name,optional=True);(output/name).write_bytes(r.stdout)
        if read(ROOT+'/enabled')!=b'SUPRA-PERSISTENT-1\n':raise ValueError('V1 enable token differs')
        run('test ! -e '+ROOT+'/disabled')
        if b'rdonly' not in run('df -g /fs/sda0').stdout:raise ValueError('Filesystem protection differs')
        for process in ['NavNBTEvoController','HmiMain3D']:
            r=run('slay -p '+process,optional=True);pid=r.stdout.strip()
            if r.returncode!=1 or not pid.isdigit():raise ValueError('Factory process identity differs')
            if b'ff-experimental.so' not in run('pidin -p '+pid.decode()+' mem').stdout:raise ValueError('Factory hook missing')
        if phase=='pause':
            # The resident writes this terminal file on exit, not while running.
            # Only proven absence is acceptable; unreadable existing files fail.
            missing=run('test ! -e '+STATE+'/resident.status',optional=True)
            if missing.returncode not in (0,1):raise ValueError('Cannot determine resident status presence')
            status=None if missing.returncode==0 else read(STATE+'/resident.status')
            if status!=b'STOPPED\n':
                healthy()
                if b'CLEAN' not in run(STOP).stdout:raise ValueError('No CLEAN stop acknowledgement')
                for _ in range(40):
                    if read(STATE+'/resident.status')==b'STOPPED\n':break
                    sleep(.1)
            quiet()
        elif phase=='verify-return':
            healthy();before=rpm_progress(read(STATE+'/active.jsonl'));heartbeat=read(STATE+'/heartbeat')
            sleep(1.1)
            if heartbeat==read(STATE+'/heartbeat'):raise ValueError('Heartbeat not advancing')
            require_rpm_advance(before,rpm_progress(read(STATE+'/active.jsonl')));healthy()
        report=dict(passed=True,phase=phase,files_verified=len(rows),installed_files_modified=False,
                    runtime_restored_verified=phase=='verify-return',visual_cleanup_verified=False)
        (output/'result.json').write_text(json.dumps(report,indent=2)+'\n');return report
    except BaseException as e:
        (output/'result.json').write_text(json.dumps(dict(passed=False,phase=phase,error=str(e)),indent=2)+'\n');raise

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase',choices=['capture','pause','verify-return']);p.add_argument('--execute',action='store_true')
    p.add_argument('--head');p.add_argument('--ssh-socket',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--factory-overlays-closed',action='store_true');p.add_argument('--v1-visible',action='store_true')
    a=p.parse_args()
    if not a.execute:
        print(json.dumps(dict(phase=a.phase,network=False,files=len(contract()[0]),installed_files_modified=False,
            pause='Existing supervisor cooperative stop only',return_method='Owner normal restart; verify-return only observes')));return
    if not all([a.head,a.ssh_socket,a.output]):p.error('Explicit head, verified SSH socket and new output required')
    if a.phase=='pause' and not a.factory_overlays_closed:p.error('Current closed factory overlays confirmation required')
    if a.phase=='verify-return' and not a.v1_visible:p.error('Visible V1 after owner restart required')
    print(json.dumps(execute(Remote(a.ssh_socket,a.head),a.phase,a.output,a.factory_overlays_closed,a.v1_visible),indent=2))

if __name__=='__main__':main()
