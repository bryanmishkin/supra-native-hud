#!/usr/bin/env python3
"""Summarize closed paired-boot evidence; never infer a car qualification."""
import argparse, hashlib, json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--evidence',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(); assert not a.output.exists(); e=a.evidence.resolve()
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
boots=[]
names=['capture-mipi-trace-02','capture-mipi-acceptance-02','capture-mipi-clock-01',
       'capture-link-control-01','capture-link-hold-01','capture-adaptive-fp-01',
       'capture-link-hold-02','capture-atomic-hold-01',
       'capture-host-fp-01','capture-host-atomic-01']
for name in names:
 d=e/name; b=d/'boot' if (d/'boot').is_dir() else d
 assert (b/'exit.json').is_file(), 'Refuse an active boot'
 exit_info=json.loads((b/'exit.json').read_text())
 assert all(exit_info['originals_unchanged'].values())
 f=b/'supra-mid/run/q_ser0.txt'; t=f.read_text(errors='replace')
 row=dict(run=name,log_sha256=sha(f),native_reset_requests=t.count('WDGM RequestReset'),
          supervision_failures=t.count('WDGM supervision failed'),
          spi_wait_209=t.count('gh_SPI_Wait: 209'),
          capture_start_failures=t.count('gh_VC_StartCapture() failed'),
          capture_start_requests=t.count('Notify KSS to turn the capturing on'),
          capture_stop_requests=t.count('Notify KSS to turn the capturing off'),
          original_inputs_unchanged=True)
 f=d/'link-edges.jsonl'
 if f.exists():
  rows=[json.loads(x) for x in f.read_text().splitlines()]
  edges=[x for x in rows if x.get('kind')=='ready-edge-attempt']
  row['ready_edge_observation']=dict(sha256=sha(f),records=len(rows),truncated=any(x.get('truncated') for x in rows))
  if edges:
   first,last=edges[0],edges[-1]
   row['ready_edge_observation'].update(first=first,last=last,
       host_span_seconds=(last['host_ns']-first['host_ns'])/1e9,
       fp_span_seconds=(last['fp_ns']-first['fp_ns'])/1e9,
       gp_span_seconds=(last['gp_ms']-first['gp_ms'])/1000)
 boots.append(row)
resident=[]
for n in (6,7,9,11,15,17,19):
 d=e/('resident-receiver-%02d'%n); f=d/'result.json'; result=json.loads(f.read_text())
 assert result['passed'] and result['events']==23 and result['originals_unchanged']
 resident.append(dict(run=d.name,sha256=sha(f),**result))
rejected=[]
for n,boot in [(10,'capture-mipi-clock-01'),(12,'capture-link-hold-01'),(13,'capture-adaptive-fp-01'),(14,'capture-link-hold-02')]:
 d=e/('resident-receiver-%02d'%n)
 assert d.is_dir() and not (d/'events.json').exists()
 rejected.append(dict(run=d.name,boot=boot,scope='No accepted factory baseline or application events; observed baseline timeout retained separately'))
abort=e/'capture-link-endurance-01/native-health-refusal.json'
assert abort.is_file()
atomic=json.loads((e/'resident-receiver-16/result.json').read_text())
assert not atomic['passed'] and atomic['native_reset_requests']>0
atomic_endurance=json.loads((e/'resident-receiver-16/endurance.json').read_text())
value=dict(schema=1,scope=__doc__,installation_ready=False,boots=boots,
           supervisor_passes=resident,rejected_baseline_runs=rejected,
           endurance_refusal=dict(sha256=sha(abort),**json.loads(abort.read_text())),
           atomic_hold_endurance=dict(result=atomic,**{k:v for k,v in atomic_endurance.items() if k!='samples'}),
           limitations=['Frame title and full cleanup guards are not every-frame numeric pixel correspondence.',
             'Different processor-clock spans establish timing divergence, not its exclusive causality.',
             'Ready edges while pending also occur in healthy runs; not sufficient evidence of the failure cause.',
             'No receiver firmware changes, physical transport qualification or vehicle execution.'])
value['later_restart_failures']=[]
for n in (18,21):
 f=e/('resident-receiver-%02d'%n)/'result.json';r=json.loads(f.read_text());assert not r['passed']
 value['later_restart_failures'].append(dict(path=str(f.relative_to(e)),sha256=sha(f),result=r))
value['serial_restart_sequences']=[]
for d in sorted(e.glob('restart-qualification-*')):
 f=d/'result.json'
 if not f.is_file():continue # Running/unfinished experiments are never closure evidence.
 assert (d/'paired/boot/exit.json').is_file()
 value['serial_restart_sequences'].append(dict(path=str(f.relative_to(e)),sha256=sha(f),result=json.loads(f.read_text())))
for key,path in [('native_qnx_guard','trial-guard-native-04/result.json'),('expanded_upgrade_rehearsal','upgrade-rehearsal-04/result.json')]:
 f=e/path;assert f.is_file();r=json.loads(f.read_text());assert r['passed']
 value[key]=dict(path=path,sha256=sha(f),passed=True,scope=r['scope'])
a.output.write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(dict(supervisor_passes=len(resident),boot_results=[{k:r[k] for k in ('run','native_reset_requests','capture_start_failures')} for r in boots],installation_ready=False)))
