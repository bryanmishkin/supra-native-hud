"""Host worker, real refused loopback HSFZ endpoint, modeled MOST and RPM.
Not a vehicle, QNX, native tunnel service or source-age qualification.
"""
import argparse,json,os,subprocess,tempfile,threading,time,shutil,signal,socket
from pathlib import Path
from v22_integration import V22Server

CASES=('defaults','all-extra','missing-provider','wrong-ecu','invalid-gear','slow-provider','stop-wait','measured-defaults','measured-extra','measured-mixed','late-recovery','provider-loss','ramp','delayed-caller','factory-yield')
def run(exe,profile,out,cases=CASES):
 out.mkdir(parents=True,exist_ok=False);results=[]
 for case in cases:
  root=Path(tempfile.mkdtemp(prefix='cablefree-metrics-'));server=V22Server('gears',root);done=threading.Event()
  # Refuse to run over another job's diagnostic listener. We never stop it.
  with socket.socket() as check:check.bind(('127.0.0.1',6801))
  listener=socket.socket();listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);listener.bind(('127.0.0.1',30502));listener.listen();listener.settimeout(.1);server.sockets.append(listener)
  ric_thread=threading.Thread(target=server.serve,args=(listener,server.ric),daemon=True);ric_thread.start();server.threads.append(ric_thread)
  def rpm():
   while not done.is_set():
    t=time.clock_gettime_ns(time.CLOCK_MONOTONIC)//1000000;p=root/'rpm.tmp';p.write_text(f'4000 {t}\n');p.replace(root/'rpm');done.wait(.01)
  thread=threading.Thread(target=rpm);thread.start()
  try:
   slots='5,6,7,8,9' if case in ('all-extra','measured-extra','ramp') else '1,4,5,6,8' if case=='measured-mixed' else '0,1,2,3,4'
   prefs=root/'prefs';prefs.write_text(f'SUPRA-DISPLAY-21\ncolor=3\nslots={slots}\n');prefs.chmod(0o600)
   env={k:v for k,v in os.environ.items() if not k.startswith('SUPRA_')}
   env.update(SUPRA_TEST_RPM_FILE=str(root/'rpm'),SUPRA_V24_DISPLAY_FILE=str(prefs),SUPRA_V21_METRIC_TIMING='1',SUPRA_V22_TRIP_BASE=str(root/'trip'),SUPRA_V2_BOOST_ERRORS=str(root/'errors'))
   if case=='ramp':
    (root/'style').write_text('4\n');(root/'style').chmod(0o600);env['SUPRA_V23_STYLE_FILE']=str(root/'style')
   if case=='missing-provider':env['SUPRA_TEST_NO_FACTORY_DIAGNOSTICS']='1'
   if case=='wrong-ecu':env['SUPRA_TEST_FACTORY_WRONG_ECU']='1'
   if case=='invalid-gear':env['SUPRA_TEST_FACTORY_BAD_GEAR']='1'
   if case in ('slow-provider','stop-wait'):env['SUPRA_TEST_FACTORY_DIAGNOSTIC_DELAY_MS']='110'
   if case.startswith('measured-') or case=='delayed-caller':env['SUPRA_TEST_FACTORY_MEASURED_TIMING']='1'
   if case=='delayed-caller':env['SUPRA_TEST_FACTORY_CALLER_DELAY_MS']='55'
   if case in ('late-recovery','provider-loss'):
    env['SUPRA_TEST_FACTORY_MEASURED_TIMING']='1'
    env['SUPRA_TEST_FACTORY_RECOVER_DELAY_AT' if case=='late-recovery' else 'SUPRA_TEST_FACTORY_LOST_AFTER']='7' if case=='late-recovery' else '12'
   # Host-only journal allocation; no resident/vehicle startup is implied.
   for suffix in ('.jsonl','.previous.jsonl','.critical.jsonl','.critical.previous.jsonl','.lock'):
    (root/('trip'+suffix)).write_text('');(root/('trip'+suffix)).chmod(0o600)
   while not (root/'rpm').exists():time.sleep(.001)
   # .1 has NO diagnostic listener; this is real ECONNREFUSED,
   # not a successful TCP connection followed by a modeled protocol rejection.
   proc=subprocess.Popen([str(exe),'--parked-v2-wide-combined-candidate',str(profile),'127.0.0.1','127.0.0.1','127.0.0.1','test-only','8' if case.startswith('measured-') else '5',str(root/'journal')],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   if case=='stop-wait':time.sleep(.9);proc.send_signal(signal.SIGTERM)
   if case=='factory-yield':
    time.sleep(1)
    with socket.socket(socket.AF_UNIX) as handoff:
     handoff.settimeout(3);handoff.connect(str(root/'journal')+'.handoff');handoff.sendall(b'YIELD1\n');assert handoff.recv(64)==b'CLEAN\n'
    assert not server.resources,'handoff acknowledged before cleanup'
   stdout,stderr=proc.communicate(timeout=13);(root/'stdout').write_bytes(stdout);(root/'stderr').write_bytes(stderr)
   result=json.loads(stdout);assert proc.returncode==0 and result['cleanup_verified'] and not server.resources and not server.errors,(case,result,stderr,server.errors)
   rows=[json.loads(x) for x in (root/'journal').read_text().splitlines()];primary=[r for r in rows if r.get('v2_frame')];gears=[r for r in rows if r.get('manual_gear')]
   diagnostic_rows=[json.loads(x) for x in (root/'journal.pressure.jsonl').read_text().splitlines()]
   pressures=[r for r in diagnostic_rows if r.get('diagnostic_transport')=='factory_most_candidate' and r.get('pressure_did') in ('4205','4201')]
   failures=[r for r in diagnostic_rows if r.get('boost_event')=='failure']
   if case=='missing-provider':assert failures and failures[0]['reason']=='connect completion' and failures[0]['system_error_name']=='ECONNREFUSED', 'not a refused connection control'
   else:assert not any(r.get('system_error_name')=='ECONNREFUSED' for r in failures),'factory-ready startup tried TCP first'
   metricframes=[r for r in rows if r.get('metric_frame')];extras=sorted({s['metric'] for r in metricframes for s in r['sources'] if s['valid'] and s['metric']>=5})
   if case=='defaults':assert primary[-1]['boost_visible'] and gears[-1]['valid'] and gears[-1]['gear']==3 and pressures
   if case=='ramp':
    assert gears[-1]['valid'] and gears[-1]['gear']==3 and not pressures and not extras
    assert all(r['dashboard_style']==4 for r in rows if 'dashboard_style' in r)
    assert prefs.read_text()==f'SUPRA-DISPLAY-21\ncolor=3\nslots={slots}\n'
   if case in ('all-extra','measured-extra'):assert not pressures and not any(g['valid'] for g in gears),'hidden primary metrics were polled'
   if case=='all-extra':assert extras==[5,6,7,8,9] and all(s['valid'] for s in metricframes[-1]['sources']),extras
   if case.startswith('measured-'):
    (root/'measured-observation.json').write_text(json.dumps({'boost_ever':any(r['boost_visible'] for r in primary),'extras_seen':extras,'last_sources':metricframes[-1]['sources']},indent=2)+'\n')
    assert all(s['valid'] for s in metricframes[-1]['sources']),(case,metricframes[-1]['sources'])
    if case!='measured-extra':assert primary[-1]['boost_visible'] and gears[-1]['valid'] and gears[-1]['gear']==0
    if case=='measured-extra':assert extras==[5,6,7,8,9],extras
    first=next(i for i,r in enumerate(metricframes) if all(s['valid'] for s in r['sources']))
    bad=[r for r in metricframes[first:] if not all(s['valid'] for s in r['sources'])]
    (root/'steady-coverage.json').write_text(json.dumps({'frames':len(metricframes)-first,'unavailable_frames':len(bad),'first_unavailable':bad[:1]},indent=2)+'\n')
    assert not bad,('healthy measured cadence creates unavailable fields',case,len(bad))
    expected={1:0.01246418,4:0,5:204.8,6:192.2,7:14.84,8:0,9:99}
    for r in metricframes[first:]:
     for s in r['sources']:
      if s['metric'] in expected:assert abs(s['value']-expected[s['metric']])<.00001,(case,s)
   if case=='delayed-caller':
    assert primary[-1]['boost_visible'] and gears[-1]['valid'] and pressures
    assert any(r['caller_returned_ms']-r['requested_ms']>100 and r['received_ms']-r['requested_ms']<100 for r in pressures)
    assert not failures, failures
   critical=[json.loads(x) for x in (root/'trip.critical.jsonl').read_text().splitlines()]
   assert any(r.get('rpm_exit_state') for r in critical),'missing retained RPM exit evidence'
   if case=='provider-loss':assert any(r.get('diagnostic_route_state')==4 for r in critical),critical
   if case=='invalid-gear':assert primary[-1]['boost_visible'] and not any(g['valid'] for g in gears)
   if case=='late-recovery':assert failures and primary[-1]['boost_visible'] and gears[-1]['valid'], 'late-drained transaction did not recover'
   if case=='provider-loss':
    assert any(r['boost_visible'] for r in primary) and not primary[-1]['boost_visible'] and not gears[-1]['valid'], 'lost provider retained stale values'
   if case in ('missing-provider','wrong-ecu','slow-provider','stop-wait'):assert not any(r['boost_visible'] for r in primary) and not any(g['valid'] for g in gears)
   assert server.connections==0,'unexpected HSFZ peer use'
   stamps=[r['sample_ms'] for r in rows if 'rpm' in r and 'sample_ms' in r];gap=max(b-a for a,b in zip(stamps,stamps[1:]));assert gap<100,(case,gap)
   results.append(dict(case=case,cleanup=True,hsfz_peer_connections=server.connections,valid_extra_metrics=extras,boost_final=primary[-1]['boost_visible'],gear_final=gears[-1]['valid'],max_rpm_gap_ms=gap,factory_pressure_replies=len(pressures),qualification='modeled MOST and RPM; actual host worker and loopback renderer'))
  finally:
   done.set();thread.join();server.close();shutil.copytree(root,out/case)
 (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('exe',type=Path);p.add_argument('profile',type=Path);p.add_argument('out',type=Path);p.add_argument('--cases',nargs='+',choices=CASES);a=p.parse_args();run(a.exe.resolve(),a.profile.resolve(),a.out.resolve(),a.cases or CASES)
