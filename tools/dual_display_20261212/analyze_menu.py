#!/usr/bin/env python3
"""Verify read-only native observations around the owned emulated HMI restart."""
import argparse,hashlib,json,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('output',type=Path);a=p.parse_args();assert not a.output.exists();data=(a.run/'serial.log').read_bytes();s=data.decode(errors='replace');mark='SUPRA_EMULATED_RESTART_OLD_PID_GONE';assert s.count(mark)==1
before,after=s.split(mark);values=lambda t:re.findall(r'SUPRA_NATIVE_CLUSTER_HEX ([0-9a-f]+)',t)
b=values(before);c=values(after);assert b and len(c)>=3 and b[-1]==c[-1]
text=bytes.fromhex(c[-1]).decode();assert text=='SUPRA-CLUSTER-1\nmode=1\nlayout=2\nslots=8,2,3,5\n'
assert 'seq=1 active=1' in after and 'dashboard=0' in after and 'dashboard=1' in after
for key in ('shift-light-enabled','shift-mode','shift-rpm','dashboard-style','tach-color'):
 vals=re.findall(r'SUPRA_NATIVE_FILE /var/opt/supra-hud/v1/'+key+r' ([^\r\n]+)',s);assert vals and set(vals)=={'absent'},(key,set(vals))
for key in ('PROFILE','MINIMAL'):
 vals=re.findall('SUPRA_NATIVE_'+key+r'_HEX ([^\r\n]+)',s);assert vals and set(vals)=={'absent'},(key,set(vals))
result=dict(passed=True,scope='Original native HmiMain3D and menu callbacks, native controller events, retained graphics/context accommodations. Rehearsal adds read-only observations, initial page event and owned HMI restart request only. No vehicle.',cluster_preference_hex=c[-1],cluster_preference=text,seven_other_preferences_unchanged=True,dashboard_off_survived_restart=True,dashboard_reenabled_by_native_action=True,post_restart_observations=len(c),serial_sha256=hashlib.sha256(data).hexdigest(),screenshots={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in a.run.glob('*.png')})
a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='screenshots'}))
