#!/usr/bin/env python3
"""Qualified two-file repair over an existing authenticated owner session.

Native qualification uses only new private AF_UNIX sockets and fake factory
libraries. No factory process is attached or restarted. Activation still needs
an owner normal restart and a separate post-restart health check.
"""
import argparse
import hashlib
import json
import re
import shlex
import time
from pathlib import Path
from handoff_repair_transaction import HandoffRepair
from prepare_handoff_recovery import CANDIDATES
from repair_clean_rpm_disable import check_empty_pool
from run_v1_validation import Remote
from v2_upgrade import ROOT, Target, need, sha
from verify_installed_v241_baseline import contract

class RepairTarget(Target):
    def __init__(self, remote, out, kit, tests):
        super().__init__(remote, out)
        self.kit, self.tests = Path(kit), Path(tests)
        self.runtime = None
        self.baseline, self.paths = contract()
        self.repair = HandoffRepair(self, self.kit)

    def verify_private_directory(self, path):
        q = shlex.quote(path)
        row = self.run('[ -d '+q+' ] && [ ! -L '+q+' ] && ls -ldn '+q).decode().split()
        need(len(row)>=8 and row[0]=='drwx------' and row[2:4]==['0','0'], 'Directory ownership/mode differs')

    def verify_stopped(self):
        for name in ('supra-resident-qnx','supra-standalone-parked-qnx'):
            # slay -p queries PIDs only. No signal is sent.
            raw = self.run('slay -p '+name)
            need(not raw.strip(), 'HUD process is still running: '+name)
        self.run('[ ! -S /tmp/supra-hud-v1/factory.sock ] && [ ! -S /tmp/supra-hud-v1/active.jsonl.handoff ]')

    def sync(self):
        p = self.paths['supra-resident-qnx']
        need(sha(self.regular(p)) in (self.baseline['supra-resident-qnx'], CANDIDATES['supra-resident-qnx']), 'Unknown sync implementation')
        need(self.run(shlex.quote(p)+' --sync-state')==b'STATE_SYNCED\n', 'Sync not confirmed')

    def verify_empty_pool(self):
        rows = check_empty_pool(self.remote)
        (self.out/('empty-pool-%d.json'%time.time_ns())).write_text(json.dumps(rows,indent=2)+'\n')
        need(len(rows)==10 and all(x['present'] is False for x in rows), 'Receiver ownership unknown')

    def verify_candidate_runtime(self, candidates):
        need(candidates==CANDIDATES, 'Different candidate')
        candidate = self.repair.stage+'/candidate'
        for name,digest in candidates.items():
            need(sha(self.regular(candidate+'/'+name))==digest, 'Runtime candidate changed')
        if self.runtime is not None:
            need(self.runtime['passed'] and self.runtime['candidates']==candidates, 'Invalid qualification receipt')
            return
        fixture = self.repair.stage+'/native-tests'
        if not self.exists(fixture): self.mkdir(fixture)
        self.verify_private_directory(fixture)
        source_hashes = {}
        for name in ('test-nav','test-hmi','libfake-nav.so','libfake-hmi.so'):
            body=(self.tests/name).read_bytes();source_hashes[name]=sha(body)
            self.repair.once(fixture+'/'+name,body,0o700)
        work='/tmp/hqr-'+str(time.time_ns())[-12:]
        self.mkdir(work);self.verify_private_directory(work)
        rows=[]
        need(self.run(shlex.quote(candidate+'/supra-resident-qnx')+' --sync-state')==b'STATE_SYNCED\n', 'Candidate supervisor loader failed')
        for role in ('nav','hmi'):
            for mode in ('clean','fragmented','lost','timeout','missing'):
                case=work+'/'+role+'-'+mode;self.mkdir(case)
                trace=case+'/trace'
                command='LD_LIBRARY_PATH='+shlex.quote(fixture)+' LD_PRELOAD='+shlex.quote(candidate+'/libsupra-navigation-handoff-experimental.so')+' '+shlex.quote(fixture+'/test-'+role)+' '+shlex.quote(case)+' '+mode+' '+shlex.quote(trace)
                result=self.run(command)
                need(result.count(b'FACTORY_SEND\n')==1 and ('PASS role='+role+' mode='+mode).encode() in result,'Native test did not pass')
                events=self.regular(trace)
                expected=b'BROKER_UNCERTAIN' if mode in ('lost','timeout') else (b' CLEAN\n' if mode=='missing' else b'BROKER_CLEAN')
                need(expected in events,'Missing native lifecycle evidence')
                if mode=='missing':need(b'BROKER_CONNECT_FAILED' in events,'Missing connection failure evidence')
                need(events.count(b' FACTORY_SEND\n')==1,'Unexpected send count')
                (self.out/(role+'-'+mode+'.trace')).write_bytes(events)
                rows.append({'role':role,'mode':mode,'output':result.decode(),'trace_sha256':sha(events)})
        self.runtime={'passed':True,'candidates':candidates,'fixture_hashes':source_hashes,'cases':rows,'target_work':work,'scope':'Actual QNX private socket/fake-factory execution. No physical factory traffic or road-endurance claim.'}
        (self.out/'native-runtime.json').write_text(json.dumps(self.runtime,indent=2)+'\n')
        self.verify_stopped()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute',action='store_true')
    for name in ('kit','tests','ssh-socket','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    if not a.execute:p.error('Explicit --execute and existing owner-authorized session required')
    need(not a.output.exists(),'Refuse to overwrite repair evidence')
    b=RepairTarget(Remote(a.ssh_socket,'169.254.199.119'),a.output,a.kit,a.tests)
    need(b'QNX hu-omap 6.5.0' in b.run('uname -a'),'Wrong target')
    u=b.repair
    result={'stage':u.stage,'phase':'preflight','candidate_saved':False}
    def save():(a.output/'repair-result.json').write_text(json.dumps(result,indent=2)+'\n')
    save()
    try:
        u.stage_files();result['phase']='staged';save()
        b.verify_candidate_runtime(CANDIDATES);b.verify_empty_pool();result['phase']='qualified';save()
        u.switch('candidate');result['phase']='replaced';save()
        result.update(u.activate());result['phase']='awaiting-owner-restart';save()
        print(json.dumps(result),flush=True)
    except Exception as e:
        result['error']=str(e);save()
        # Preserve inhibition and exact outcome. Never clear an unknown fault.
        raise

if __name__=='__main__':main()
