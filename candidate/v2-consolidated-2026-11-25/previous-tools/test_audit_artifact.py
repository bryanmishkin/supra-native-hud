#!/usr/bin/env python3
"""Test-only binaries on the local host. No actual vehicle communication."""
import argparse, subprocess, tempfile, json
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('host_directory',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    records=[]
    for width in (64,68):
        binary=a.host_directory.resolve()/f'composite-{width}-audit-only-host'
        assert binary.is_file() and binary.read_bytes()[:4]==b'\x7fELF'
        r=subprocess.run([str(binary),'--self-check'],capture_output=True,text=True,timeout=3)
        assert r.returncode==0 and json.loads(r.stdout)=={'self_check':True,'vehicle_io':False}
        records.append({'width':width,'case':'self-check','pass':True})
        with tempfile.TemporaryDirectory() as d:
            journal=Path(d)/'journal'
            profile=Path(d)/'nonexistent-profile'
            args=[str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','1',str(journal)]
            modes=[['--parked-composite-demo',*args],['--parked-composite-extent',*args],['--parked-composite-rpm',*args],['--parked-composite-demo',*args,'--retain-unchanged'],['--probe-rpm','127.0.0.1','127.0.0.1'],['--probe-boost-candidate','127.0.0.1','127.0.0.1'],['--probe-factory-rpm'],['--parked-v2-guidance-stopped',*args],['--parked-v2-boost-candidate',*args],['--parked-guidance-stopped',*args],['--continuous-parked-guidance-stopped',*args],[],['--self-check','extra'],['--unknown']]
            for m in modes:
                r=subprocess.run([str(binary),*m],capture_output=True,text=True,timeout=3)
                assert r.returncode==64 and 'Audit-only artifact: vehicle I/O disabled.' in r.stderr and not journal.exists(),(m,r.returncode,r.stdout,r.stderr)
                records.append({'width':width,'case':' '.join(m[:1]) if m else 'no arguments','retain':'--retain-unchanged' in m,'pass':True,'no_journal':True})
    result={'cases':len(records),'pass':all(x['pass'] for x in records),'results':records,'scope':'Linux host gate tests; no QNX target compile or runtime acceptance.'};a.output.write_text(json.dumps(result,indent=2)+'\n');print(f'{len(records)}/{len(records)} audit-only entry-point tests passed')
if __name__=='__main__': main()
