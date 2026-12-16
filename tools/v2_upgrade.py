#!/usr/bin/env python3
"""Pinned reference-car upgrade. Default is an offline plan; never reboots.
Stage and freeze are separate. Permanent startup is retained during switching;
the transaction's inhibition prevents startup until exact activation checks pass.
Trials require an explicit opt-in. Rollback accepts only the pinned versions.
"""
import argparse,hashlib,json,re,shlex,time,uuid
from pathlib import Path
from run_v1_validation import Remote
from verify_current_v1_test_baseline import contract
from verify_installed_v2_baseline import contract as installed_v2_contract
from verify_installed_v21_baseline import contract as installed_v21_contract
from verify_installed_v22_baseline import contract as installed_v22_contract
from verify_installed_v23_baseline import contract as installed_v23_contract
from verify_installed_v231_baseline import contract as installed_v231_contract
from verify_installed_v231_baseline import CANDIDATE_WORKER as V24_WORKER
from verify_installed_v24_baseline import contract as installed_v24_contract, CORRECTED_WORKER as V241_WORKER
from verify_installed_v241_baseline import contract as installed_v241_contract, RAMP_WORKER
from verify_installed_v241_handoff_baseline import contract as installed_handoff_contract, REVISION as HANDOFF_REVISION, PRESERVED as HANDOFF_PRESERVED
from stability_upgrade_contract import FORMAT as STABILITY_FORMAT, VERSION as STABILITY_VERSION, PUBLIC_VERSION as STABILITY_PUBLIC, CANDIDATES as STABILITY_CANDIDATES
from minimal_upgrade_contract import FORMAT as MINIMAL_FORMAT, VERSION as MINIMAL_VERSION, PUBLIC_VERSION as MINIMAL_PUBLIC, CANDIDATES as MINIMAL_CANDIDATES
from organized_upgrade_contract import FORMAT as ORGANIZED_FORMAT, VERSION as ORGANIZED_VERSION, PUBLIC_VERSION as ORGANIZED_PUBLIC, CANDIDATES as ORGANIZED_CANDIDATES
from rpm_display_upgrade_contract import FORMAT as RPM_DISPLAY_FORMAT, VERSION as RPM_DISPLAY_VERSION, PUBLIC_VERSION as RPM_DISPLAY_PUBLIC, CANDIDATES as RPM_DISPLAY_CANDIDATES, installed_contract as installed_recovery_contract, REVISION as RECOVERY_REVISION
from verify_installed_minimal_baseline import contract as installed_minimal_contract, REVISION as MINIMAL_REVISION
from frame_stability_upgrade_contract import FORMAT as FRAME_FORMAT, VERSION as FRAME_VERSION, PUBLIC_VERSION as FRAME_PUBLIC, BASELINE_VERSION as FRAME_BASELINE, PUBLIC_BASELINE as FRAME_PUBLIC_BASELINE, CANDIDATES as FRAME_CANDIDATES, installed_contract as installed_frame_contract, REVISION as FRAME_REVISION
from recovery_records_upgrade_contract import FORMAT as RECORD_FORMAT, VERSION as RECORD_VERSION, PUBLIC_VERSION as RECORD_PUBLIC, BASELINE_VERSION as RECORD_BASELINE, PUBLIC_BASELINE as RECORD_PUBLIC_BASELINE, CANDIDATES as RECORD_CANDIDATES, installed_contract as installed_record_contract, REVISION as RECORD_REVISION
from horizontal_upgrade_contract import FORMAT as HORIZONTAL_FORMAT, VERSION as HORIZONTAL_VERSION, PUBLIC_VERSION as HORIZONTAL_PUBLIC, BASELINE_VERSION as HORIZONTAL_BASELINE, PUBLIC_BASELINE as HORIZONTAL_PUBLIC_BASELINE, CANDIDATES as HORIZONTAL_CANDIDATES, installed_contract as installed_rpm_display_contract, REVISION as RPM_DISPLAY_REVISION
V23_FORMATS=('supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT)
ROOT='/var/opt/supra-hud/v1';STATE='/tmp/supra-hud-v1'
NAMES=('supra-resident-qnx','supra-standalone-parked-qnx')
MARK=b'V2 upgrade transaction; startup inhibited\n'
TOKENS={'enabled':b'SUPRA-PERSISTENT-1\n','armed':b'SUPRA-TRIAL-1\n','consumed':b'SUPRA-TRIAL-1\n'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def load(kit):
 m=json.loads((kit/'manifest.json').read_text())
 need(m.get('format') in ('supra-v2-upgrade-1','supra-v21-upgrade-1','supra-v22-upgrade-1','supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT),'Unknown upgrade format')
 if m['format']==RECORD_FORMAT:
  h,p=installed_record_contract()
  need(m.get('baseline_revision')==RECORD_REVISION,'Wrong installed December 16 baseline revision')
  need(m.get('baseline_version')==RECORD_BASELINE and m.get('candidate_version')==RECORD_VERSION,'Wrong recovery-record labels')
  need(m.get('public_baseline')==RECORD_PUBLIC_BASELINE and m.get('public_candidate')==RECORD_PUBLIC,'Wrong recovery-record public mapping')
  need(m['v2']==RECORD_CANDIDATES,'Unreviewed recovery-record pair')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menus_unchanged') is True and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing preservation contract')
 elif m['format']==FRAME_FORMAT:
  h,p=installed_frame_contract()
  need(m.get('baseline_revision')==FRAME_REVISION,'Wrong installed 2.2 baseline revision')
  need(m.get('baseline_version')==FRAME_BASELINE and m.get('candidate_version')==FRAME_VERSION,'Wrong stabilization labels')
  need(m.get('public_baseline')==FRAME_PUBLIC_BASELINE and m.get('public_candidate')==FRAME_PUBLIC,'Wrong stabilization public mapping')
  need(m['v2']==FRAME_CANDIDATES and m['v2'][NAMES[0]]==h[NAMES[0]],'Unreviewed stabilization worker or changed supervisor')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menus_unchanged') is True and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing preservation contract')
 elif m['format']==HORIZONTAL_FORMAT:
  h,p=installed_rpm_display_contract()
  need(m.get('baseline_revision')==RPM_DISPLAY_REVISION,'Wrong installed public 2.2 baseline revision')
  need(m.get('baseline_version')==HORIZONTAL_BASELINE and m.get('candidate_version')==HORIZONTAL_VERSION,'Wrong horizontal labels')
  need(m.get('public_baseline')==HORIZONTAL_PUBLIC_BASELINE and m.get('public_candidate')==HORIZONTAL_PUBLIC,'Wrong horizontal public mapping')
  need(m['v2']==HORIZONTAL_CANDIDATES and m['v2'][NAMES[0]]==h[NAMES[0]],'Unreviewed horizontal worker or changed stability supervisor')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menu_package')=='../menu-upgrade' and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing horizontal preservation contract')
 elif m['format']==RPM_DISPLAY_FORMAT:
  h,p=installed_recovery_contract()
  need(m.get('baseline_revision')==RECOVERY_REVISION,'Wrong installed recovery baseline revision')
  need(m.get('baseline_version')==ORGANIZED_VERSION and m.get('candidate_version')==RPM_DISPLAY_VERSION,'Wrong RPM/display labels')
  need(m.get('public_baseline')==ORGANIZED_PUBLIC and m.get('public_candidate')==RPM_DISPLAY_PUBLIC,'Wrong release mapping')
  need(m['v2']==RPM_DISPLAY_CANDIDATES,'Unreviewed RPM/display pair')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menus_unchanged') is True and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing preservation contract')
 elif m['format']==ORGANIZED_FORMAT:
  h,p=installed_minimal_contract()
  need(m.get('baseline_revision')==MINIMAL_REVISION,'Wrong installed minimal baseline revision')
  need(m.get('baseline_version')==MINIMAL_VERSION and m.get('candidate_version')==ORGANIZED_VERSION,'Wrong organized labels')
  need(m.get('public_baseline')==MINIMAL_PUBLIC and m.get('public_candidate')==ORGANIZED_PUBLIC,'Wrong organized release mapping')
  need(m['v2']==ORGANIZED_CANDIDATES,'Unreviewed organized worker/recovery supervisor pair')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menu_package')=='../menu-upgrade' and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing organized preservation contract')
 elif m['format']==MINIMAL_FORMAT:
  h,p=installed_handoff_contract()
  need(m.get('baseline_revision')==HANDOFF_REVISION,'Wrong minimal baseline revision')
  need(m.get('baseline_version')=='2.4.1' and m.get('candidate_version')==MINIMAL_VERSION,'Wrong minimal labels')
  need(m.get('public_baseline')=='2.1.1' and m.get('public_candidate')==MINIMAL_PUBLIC,'Wrong minimal release mapping')
  need(m['v2']==MINIMAL_CANDIDATES,'Unreviewed minimal worker/stabilized supervisor pair')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff preservation contract')
  need(m.get('menu_package')=='../menu-upgrade' and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing minimal preservation contract')
 elif m['format']==STABILITY_FORMAT:
  h,p=installed_handoff_contract()
  need(m.get('baseline_revision')==HANDOFF_REVISION,'Wrong stability baseline revision')
  need(m.get('baseline_version')=='2.4.1' and m.get('candidate_version')==STABILITY_VERSION,'Wrong stability labels')
  need(m.get('public_baseline')=='2.1.1' and m.get('public_candidate')==STABILITY_PUBLIC,'Wrong stability release mapping')
  need(m['v2']==STABILITY_CANDIDATES,'Unreviewed stability worker/supervisor pair')
  need(m.get('preserved_components')=={n:d for n,d in HANDOFF_PRESERVED.items() if n not in NAMES},'Changed handoff hook preservation contract')
  need(m.get('menus_unchanged') is True and m.get('settings_preserved') is True and m.get('permanent_startup_preserved') is True,'Missing stability preservation contract')
 elif m['format']=='supra-ramp-upgrade-1':
  revision=m.get('baseline_revision')
  need(revision in (None,HANDOFF_REVISION),'Unknown Ramp baseline revision')
  if revision==HANDOFF_REVISION:
   h,p=installed_handoff_contract()
   need(m.get('preserved_components')==HANDOFF_PRESERVED,'Repaired handoff preservation contract differs')
  else:
   h,p=installed_v241_contract()
   need('preserved_components' not in m,'Repair preservation requires the exact baseline revision')
  need(m.get('baseline_version')=='2.4.1' and m.get('candidate_version')=='2.4.2-ramp','Wrong Ramp labels')
  need(m.get('public_baseline')=='2.1.0' and m.get('public_candidate')=='next-Ramp-candidate','Wrong Ramp mapping')
  need(m['v2']=={NAMES[0]:h[NAMES[0]],NAMES[1]:RAMP_WORKER},'Unreviewed Ramp worker or changed supervisor')
 elif m['format']=='supra-public21-upgrade-1':
  h,p=installed_v231_contract();need(m.get('baseline_version')=='2.3.1' and m.get('candidate_version')=='2.4.1','Wrong public2.1 release labels')
  need(m.get('public_baseline')=='2.0.1' and m.get('public_candidate')=='2.1.0','Wrong public2.1 version mapping')
  need(m['v2']=={NAMES[0]:h[NAMES[0]],NAMES[1]:V241_WORKER},'Not the released correction; preserve installed supervisor')
 elif m['format']=='supra-v241-upgrade-1':
  h,p=installed_v24_contract();need(m.get('baseline_version')=='2.4' and m.get('candidate_version')=='2.4.1','Wrong correction labels')
  need(m.get('public_baseline')=='2.1-candidate' and m.get('public_candidate')=='2.1-corrected-candidate','Wrong public correction labels')
  need(m['v2']=={NAMES[0]:h[NAMES[0]],NAMES[1]:V241_WORKER},'Not the reviewed correction; preserve installed supervisor')
 elif m['format']=='supra-v24-upgrade-1':
  h,p=installed_v231_contract();need(m.get('baseline_version')=='2.3.1' and m.get('candidate_version')=='2.4','Wrong release labels')
  need(m.get('public_baseline')=='2.0.1' and m.get('public_candidate')=='2.1-candidate','Wrong public release labels')
  need(m['v2']=={NAMES[0]:h[NAMES[0]],NAMES[1]:V24_WORKER},'Not the reviewed worker; preserve installed supervisor')
 elif m['format']=='supra-v231-upgrade-1':
  h,p=installed_v23_contract();need(m.get('baseline_version')=='2.3' and m.get('candidate_version')=='2.3.1','Wrong release labels')
  need(m['v2'].get('supra-resident-qnx')==h['supra-resident-qnx'],'Timing update must preserve released supervisor')
 elif m['format'] in ('supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1'):
  h,p=installed_v22_contract();need(m.get('baseline_version')=='2.2' and m.get('candidate_version')==({'supra-v221-upgrade-1':'2.2.1','supra-v222-upgrade-1':'2.2.2','supra-v23-upgrade-1':'2.3'}[m['format']]),'Wrong release labels')
 elif m['format']=='supra-v22-upgrade-1':
  h,p=installed_v21_contract();need(m.get('baseline_version')=='2.1-repaired' and m.get('candidate_version')=='2.2','Wrong release labels')
 elif m['format']=='supra-v21-upgrade-1':
  h,p=installed_v2_contract();need(m.get('baseline_version')=='2.0' and m.get('candidate_version')=='2.1','Wrong release labels')
 else:h,p=contract()
 need(m['v1']==h and m['paths']==p,'Wrong pinned baseline contract')
 need(set(m['v2'])==set(NAMES),'Unexpected replacement inventory')
 for version in ('v1','v2'):
  for n,d in m[version].items():need(sha((kit/version/n).read_bytes())==d,'Package changed: '+n)
 return m
def sync_support(kit):
 p=kit/'sync-tool.json'
 if not p.exists():return None
 m=json.loads(p.read_text());need(m.get('file')=='support/sync-qnx','Unexpected sync support path')
 body=(kit/m['file']).read_bytes();need(sha(body)==m.get('sha256'),'Packaged sync utility changed')
 return body
class Upgrade:
 def __init__(self,backend,kit):
  self.b=backend;self.kit=kit;self.m=load(kit);self.stage=ROOT+'/.v2-upgrade-'+sha((kit/'manifest.json').read_bytes())[:16]
 def verify(self,version,mixed=False):
  for n,d in self.m['v1'].items():
   expected=self.m['v2'].get(n,d) if version=='v2' else d
   allowed={d,self.m['v2'].get(n,d)} if mixed else {expected}
   need(sha(self.b.read(self.m['paths'][n])) in allowed,'Installed bytes changed: '+n)
 def disabled(self):need(self.b.read(ROOT+'/disabled')==MARK,'Not this transaction inhibition marker')
 def healthy(self,version):
  self.verify(version)
  need(not self.b.exists(ROOT+'/disabled') and not self.b.exists(ROOT+'/armed'),'Fault/disable or unconsumed trial must be reviewed')
  need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'],'Expected persistently enabled installation')
  e=json.loads(self.b.read(STATE+'/acceptance.json'))
  need(e.get('worker_running') is True and e.get('quarantined') is False and e.get('available') is True,'Expected healthy worker with acknowledged factory idle')
  need(type(e.get('worker_starts')) is int and e['worker_starts']>0 and type(e.get('uptime_ms')) is int,'Invalid supervisor identity/timing')
  return e
 def preflight(self,version='v1'):
  # Read-only target health check. Never starts, stops, stages or clears faults.
  first=self.healthy(version);sample,beat=self.progress();self.b.wait()
  next_sample,next_beat=self.progress();last=self.healthy(version)
  need(next_sample>sample and next_beat>beat,'Heartbeat or RPM acquisition stopped')
  need(first['worker_starts']==last['worker_starts'] and last['uptime_ms']>=first['uptime_ms'],'Worker or boot changed during verification')
  return {'version':self.m.get('candidate_version' if version=='v2' else 'baseline_version',version),'machine_health_verified':True,'visual_verified':False,'restart_verified':False,'target_writes':False}
 def stage_files(self):
  self.preflight('v1')
  if self.b.exists(self.stage):
   # Resume only a complete, byte-exact stage; never repair unknown/partial data.
   self.staged();self.b.sync();return
  self.b.mkdir(self.stage)
  for version in ('v1','v2'):
   self.b.mkdir(self.stage+'/'+version)
   for n in NAMES:self.b.put(self.stage+'/'+version+'/'+n,(self.kit/version/n).read_bytes(),0o700)
  self.b.put(self.stage+'/manifest.json',(self.kit/'manifest.json').read_bytes(),0o600)
  self.b.sync()
 def staged(self):
  need(self.b.read(self.stage+'/manifest.json')==(self.kit/'manifest.json').read_bytes(),'Stage differs')
  for v in ('v1','v2'):
   for n in NAMES:need(sha(self.b.read(self.stage+'/'+v+'/'+n))==self.m[v][n],'Stage bytes differ')
 def freeze(self):
  self.staged();self.verify('v1',mixed=True)
  need(not self.b.exists(ROOT+'/disabled'),'Existing fault/disable must be reviewed')
  self.b.stop()
  need(self.b.read(ROOT+'/last-resident.status')==b'STOPPED\ncleanup_proven=true\n','Clean stop not proven')
  self.b.put(ROOT+'/disabled',MARK,0o600);self.b.sync()
 def switch(self,version):
  self.staged();self.disabled();self.verify('v1',mixed=True)
  if self.m['format'] in ('supra-ramp-upgrade-1',MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT) and version=='v2':
   if self.m['format']==HORIZONTAL_FORMAT:from horizontal_upgrade_settings import Settings
   elif self.m['format'] in (ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):from organized_upgrade_settings import Settings
   elif self.m['format']==MINIMAL_FORMAT:from minimal_upgrade_settings import Settings
   else:from ramp_upgrade_settings import Settings
   Settings(self).capture()
  # Archive activation before switching; disabled always wins across power loss.
  # Never remove a permanent installation's enable token merely to upgrade it.
  for name,token in TOKENS.items():
   p=ROOT+'/'+name
   if self.b.exists(p):
    need(self.b.read(p)==token,'Unknown activation token')
    dest=self.stage+'/saved-'+name
    if not self.b.exists(dest):self.b.put(dest,token,0o600)
    need(self.b.read(dest)==token,'Saved activation token differs; retain live token')
    self.b.sync()
    if name!='enabled':self.b.remove(p)
  for n in NAMES:
   desired=(self.kit/version/n).read_bytes();p=ROOT+'/'+n
   if self.b.read(p)==desired:continue
   temp=p+'.v2-new'
   if self.b.exists(temp):need(self.b.read(temp)==desired,'Unknown partial staging file');self.b.remove(temp)
   self.b.put(temp,desired,0o700);self.b.sync();self.b.replace(temp,p);self.b.sync()
  self.verify(version)
 def activate(self,companion=None):
  self.staged();self.verify('v2')
  need(self.b.read(self.stage+'/saved-enabled')==TOKENS['enabled'],'Prior permanent startup was not verified')
  need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'],'Permanent startup changed; use reviewed recovery')
  need(not self.b.exists(ROOT+'/armed'),'Pending trial must be reviewed')
  if self.b.exists(ROOT+'/consumed'):
   need(self.b.read(ROOT+'/consumed')==TOKENS['consumed'],'Unknown consumed token')
  if self.m['format'] in V23_FORMATS:
   need(companion is not None and companion.u is self,'Exact companion menu verification required')
   companion.verify();companion.original(companion.backup)
   need(b'rdonly' in self.b.run('df -g /fs/sda0'),'Menu filesystem is not read-only')
  inhibited=self.b.exists(ROOT+'/disabled')
  if inhibited:
   if self.m['format'] in ('supra-ramp-upgrade-1',MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
    if self.m['format']==HORIZONTAL_FORMAT:from horizontal_upgrade_settings import Settings
    elif self.m['format'] in (ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):from organized_upgrade_settings import Settings
    elif self.m['format']==MINIMAL_FORMAT:from minimal_upgrade_settings import Settings
    else:from ramp_upgrade_settings import Settings
    Settings(self).verify()
   self.disabled();self.b.sync()
   # Recheck immediately before releasing only our inhibition. A fault is
   # never equivalent to the transaction's temporary marker.
   need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'],'Permanent startup changed during activation')
   self.disabled();self.b.remove(ROOT+'/disabled')
  # Also flush on a retry after the unlink succeeded but its reply/sync was lost.
  self.b.sync()
  need(not self.b.exists(ROOT+'/disabled'),'Inhibition remains; preserve state')
  need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'],'Permanent enable readback changed')
  return {'permanent_startup_preserved':True,'already_activated':not inhibited,
          'trial_armed':False,'restart_performed':False,'runtime_verified':False}
 def arm(self,temporary_trial=False):
  need(temporary_trial,'Permanent upgrades use activate; a temporary trial requires explicit opt-in')
  self.staged();self.disabled();self.verify('v2')
  need(not any(self.b.exists(ROOT+'/'+n) for n in ('armed','consumed')),'Activation already present')
  if self.b.exists(ROOT+'/enabled'):
   need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'] and
        self.b.read(self.stage+'/saved-enabled')==TOKENS['enabled'],'Permanent startup backup differs')
   self.b.sync();self.disabled();self.b.remove(ROOT+'/enabled');self.b.sync()
  need(not any(self.b.exists(ROOT+'/'+n) for n in TOKENS),'Activation already present')
  # One-boot arm is durable before removing our exact marker, never a fault marker.
  self.b.put(ROOT+'/armed',TOKENS['armed'],0o600);self.b.sync();self.disabled();self.b.remove(ROOT+'/disabled');self.b.sync()
 def restore(self,companion=None):
  if self.m['format'] in ('supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
   need(companion is not None and companion.u is self,'Exact restored menu verification required before HUD rollback')
   self.disabled();companion.runtime();companion.original(companion.m['destination'])
   need(b'rdonly' in self.b.run('df -g /fs/sda0'),'Menu filesystem is not read-only')
  if self.m['format'] in ('supra-ramp-upgrade-1',MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
   if self.m['format']==HORIZONTAL_FORMAT:from horizontal_upgrade_settings import Settings
   elif self.m['format'] in (ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):from organized_upgrade_settings import Settings
   elif self.m['format']==MINIMAL_FORMAT:from minimal_upgrade_settings import Settings
   else:from ramp_upgrade_settings import Settings
   Settings(self).rollback()
  self.switch('v1');self.disabled()
  need(self.b.read(self.stage+'/saved-enabled')==TOKENS['enabled'],'Prior enable token missing')
  if self.b.exists(ROOT+'/enabled'):
   need(self.b.read(ROOT+'/enabled')==TOKENS['enabled'],'Unknown permanent startup state')
  else:self.b.put(ROOT+'/enabled',TOKENS['enabled'],0o600)
  self.b.sync();self.disabled();self.b.remove(ROOT+'/disabled');self.b.sync()
 def collect(self,version='v2'):
  self.verify(version)
  for name in ('acceptance.json','heartbeat','resident.status','worker.starts','worker.result','worker.stderr','last-result','active.jsonl','previous.jsonl','active.jsonl.pressure.jsonl','previous.jsonl.pressure.jsonl'):
   path=STATE+'/'+name
   if self.b.exists(path):self.b.read(path)
  for name in ('boost-errors.jsonl','boost-errors.jsonl.previous'):
   path=ROOT+'/'+name
   if self.b.exists(path):self.b.read(path)
  if self.m['format'] in ('supra-v22-upgrade-1','supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
   for path in (ROOT+'/dashboard-mode',STATE+'/dashboard-mode',ROOT+'/shift-mode',ROOT+'/shift-rpm',ROOT+'/shift-light-enabled'):
    if self.b.exists(path):self.b.read(path)
   if self.m['format'] in V23_FORMATS:
    for path in (ROOT+'/dashboard-style',ROOT+'/tach-color'):
     if self.b.exists(path):self.b.read(path)
   if self.m['format'] in ('supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
    path=ROOT+'/display-profile-v21'
    if self.b.exists(path):self.b.read(path)
   if self.m['format'] in (MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
    path=ROOT+'/minimal-display'
    if self.b.exists(path):self.b.read(path)
   names=['index']+[f'trip-{i}{suffix}' for i in range(16) for suffix in ('.start.json','.previous.jsonl','.jsonl','.critical.previous.jsonl','.critical.jsonl')]
   for name in names:
    path=ROOT+'/trips-v22/'+name
    if self.b.exists(path):self.b.read(path)
 def dashboard(self,mode):
  self.verify('v2');need(self.m['format'] in ('supra-v22-upgrade-1','supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT) and mode in ('on','off'),'Dashboard preference requires V2.2 and on/off')
  path=ROOT+'/dashboard-mode';temp=path+'.v22-new'
  if self.b.exists(path):need(self.b.read(path) in (b'on\n',b'off\n'),'Unknown dashboard preference')
  need(not self.b.exists(temp),'Unresolved dashboard preference update')
  self.b.put(temp,(mode+'\n').encode(),0o600);self.b.sync();self.b.replace(temp,path);self.b.sync()
 def shift_enabled(self,mode):
  self.verify('v2');need(self.m['format'] in ('supra-v22-upgrade-1','supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT) and mode in ('on','off'),'Shift light preference requires V2.2 and on/off')
  path=ROOT+'/shift-light-enabled';temp=path+'.v22-new'
  if self.b.exists(path):need(self.b.read(path) in (b'on\n',b'off\n'),'Unknown shift light preference')
  need(not self.b.exists(temp),'Unresolved shift light update')
  self.b.put(temp,(mode+'\n').encode(),0o600);self.b.sync();self.b.replace(temp,path);self.b.sync()
 def threshold(self,rpm):
  self.verify('v2');need(self.m['format'] in ('supra-v22-upgrade-1','supra-v221-upgrade-1','supra-v222-upgrade-1','supra-v23-upgrade-1','supra-v231-upgrade-1','supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT) and isinstance(rpm,int) and 1000<=rpm<=7000 and rpm%100==0,'Shift RPM must be 1000..7000 in steps of 100 for V2.2')
  path=ROOT+'/shift-rpm';temp=path+'.v22-new'
  if self.b.exists(path):
   old=self.b.read(path);need(len(old)==5 and old[:4].isdigit() and old[4:]==b'\n' and 1000<=int(old)<=7000 and int(old)%100==0,'Unknown shift RPM preference')
  need(not self.b.exists(temp),'Unresolved shift RPM update')
  self.b.put(temp,(str(rpm)+'\n').encode(),0o600);self.b.sync();self.b.replace(temp,path);self.b.sync()
 def preference(self,mode):
  self.verify('v2');need(mode in ('steady','flash'),'Unknown shift mode')
  path=ROOT+'/shift-mode';temp=path+'.v2-new'
  if self.b.exists(path):need(self.b.read(path) in (b'steady\n',b'flash\n'),'Unknown preference contents')
  need(not self.b.exists(temp),'Unresolved preference update')
  self.b.put(temp,(mode+'\n').encode(),0o600);self.b.sync();self.b.replace(temp,path);self.b.sync()
 def observe(self):
  self.verify('v2')
  e=json.loads(self.b.read(STATE+'/acceptance.json'))
  need(e['worker_running'] and not e['quarantined'],'Worker is not healthy')
  e['boot_token']=uuid.uuid4().hex
  boot=STATE+'/v2-acceptance-token';boottemp=boot+'.new'
  need(not self.b.exists(boottemp),'Unresolved boot observation')
  self.b.put(boottemp,e['boot_token'].encode(),0o600);self.b.replace(boottemp,boot)
  path=self.stage+'/acceptance-start.json';temp=path+'.new'
  need(not self.b.exists(temp),'Unresolved acceptance snapshot')
  self.b.put(temp,json.dumps(e).encode(),0o600);self.b.sync();self.b.replace(temp,path);self.b.sync()
 def acceptance(self):
  need(not self.b.exists(ROOT+'/disabled') and not self.b.exists(ROOT+'/armed'),'Fault or unconsumed trial')
  need(self.b.read(ROOT+'/consumed')==TOKENS['consumed'],'No consumed one-boot trial')
  e=json.loads(self.b.read(STATE+'/acceptance.json'))
  need(not e['quarantined'] and e['worker_running'] and e['worker_starts']>=3 and e['clean_stops']>=2 and e['uptime_ms']>=300000,'Continuous acceptance incomplete')
  for lane in ('navigation','radio'):need(e[lane+'_idle_commits']>=2 and e[lane+'_active_commits']>=1,'Missing factory return: '+lane)
  start=json.loads(self.b.read(self.stage+'/acceptance-start.json'))
  need(self.b.read(STATE+'/v2-acceptance-token')==start['boot_token'].encode(),'Boot changed since observation')
  need(e['worker_starts']==start['worker_starts'] and e['uptime_ms']-start['uptime_ms']>=300000,'Five uninterrupted minutes after observation required')
  return e
 def progress(self):
  raw=self.b.read(STATE+'/active.jsonl')
  lines=raw.splitlines()
  if raw and not raw.endswith(b'\n'):lines=lines[:-1]
  rows=[json.loads(line) for line in lines]
  samples=[r['sample_ms'] for r in rows if 'sample_ms' in r]
  need(bool(samples),'No completed RPM samples')
  sample=samples[-1];beat=int(self.b.read(STATE+'/heartbeat'))
  # Separate files are sampled without a shared lock; tolerate one input tick
  # of ordering skew, never an arbitrarily future-dated sample.
  need(type(sample) is int and sample>=0 and -100<=beat-sample<=1500,'RPM sample is stale or invalid')
  return sample,beat
 def commit(self,observed):
  self.staged();self.verify('v2');need(observed,'Visual startup, radio/navigation return and clear verification required')
  first_state=self.acceptance()
  sample,beat=self.progress();self.b.wait();next_sample,next_beat=self.progress()
  need(next_beat>beat and next_sample>sample,'Heartbeat or RPM acquisition stopped')
  final_state=self.acceptance()
  need(final_state['uptime_ms']>=first_state['uptime_ms'] and final_state['worker_starts']==first_state['worker_starts'],'Acceptance changed during health check')
  self.b.put(ROOT+'/enabled',TOKENS['enabled'],0o600);self.b.sync()

class Target:
 def __init__(self,remote,out,sync_tool=None,sync_sha256=None,sync_body=None):
  need((sync_tool is None and sync_sha256 is None) or (isinstance(sync_tool,str) and sync_tool.startswith('/') and bool(re.fullmatch('[0-9a-f]{64}',sync_sha256 or ''))),'Explicit sync tool requires absolute path and SHA256')
  self.sync_tool=sync_tool;self.sync_sha256=sync_sha256
  need(sync_body is None or (sync_tool is not None and sha(sync_body)==sync_sha256),'Sync support bytes differ')
  self.sync_body=sync_body
  self.remote=remote;self.out=out;out.mkdir(parents=True,exist_ok=True);self.i=len(list(out.glob('*.stdout')))
 def run(self,c,data=None):
  r=self.remote.run(c,data);self.i+=1
  (self.out/('%05d.stdout'%self.i)).write_bytes(r.stdout);(self.out/('%05d.stderr'%self.i)).write_bytes(r.stderr)
  with (self.out/'commands.jsonl').open('a') as f:f.write(json.dumps({'command':c,'returncode':r.returncode})+'\n')
  need(r.returncode==0,'Target command failed; retain evidence and inhibition');return r.stdout
 def read(self,p):return self.run('cat '+shlex.quote(p))
 def regular(self,p):
  q=shlex.quote(p);return self.run('[ -f '+q+' ] && [ ! -L '+q+' ] && cat '+q)
 def exists(self,p):return self.run('if [ -e '+shlex.quote(p)+' ] || [ -L '+shlex.quote(p)+' ]; then echo yes; else echo no; fi').strip()==b'yes'
 def mkdir(self,p):self.run('umask 077; mkdir '+shlex.quote(p))
 def put(self,p,data,mode):
  self.run('set -C; umask 077; cat > '+shlex.quote(p),data)
  need(self.read(p)==data,'Target write readback differs');self.run('chmod '+oct(mode)[2:]+' '+shlex.quote(p))
 def replace(self,a,b):self.run('mv '+shlex.quote(a)+' '+shlex.quote(b))
 def remove(self,p):self.run('rm '+shlex.quote(p))
 def sync(self):
  if self.sync_tool:
   if self.sync_body is not None and not self.exists(self.sync_tool):self.put(self.sync_tool,self.sync_body,0o700)
   need(sha(self.read(self.sync_tool))==self.sync_sha256,'Sync tool bytes changed')
   self.run(shlex.quote(self.sync_tool))
  else:self.run('sync')
 def stop(self):
  # Repeated freeze is permitted only with independently recorded clean stop.
  if not self.exists(STATE+'/resident.status') or self.read(STATE+'/resident.status')!=b'STOPPED\n':need(self.run(ROOT+'/supra-resident-qnx --stop '+STATE)==b'CLEAN\n','Stop not acknowledged')
  end=time.monotonic()+5
  while time.monotonic()<end:
   if self.exists(STATE+'/resident.status') and self.read(STATE+'/resident.status')==b'STOPPED\n':return
   time.sleep(.1)
  raise ValueError('Resident did not finish stopping')
 def wait(self):time.sleep(1.1)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase',choices=['verify-settings','preflight','verify-v1','verify-v2','verify-baseline','verify-candidate','stage','freeze','switch','activate','arm','commit','rollback','collect','collect-baseline','preference','dashboard','threshold','shift-enabled','observe']);p.add_argument('--execute',action='store_true');p.add_argument('--kit',type=Path);p.add_argument('--menu-package',type=Path);p.add_argument('--temporary-trial',action='store_true');p.add_argument('--output',type=Path);p.add_argument('--ssh-socket',type=Path);p.add_argument('--head',default='169.254.199.119');p.add_argument('--visual-acceptance-complete',action='store_true');p.add_argument('--shift-mode',choices=['steady','flash']);p.add_argument('--dashboard-mode',choices=['on','off']);p.add_argument('--shift-rpm',type=int);p.add_argument('--shift-enabled',choices=['on','off']);p.add_argument('--sync-tool');p.add_argument('--sync-sha256');a=p.parse_args()
 need(a.phase!='arm' or a.temporary_trial,'Permanent upgrades use activate; arm requires --temporary-trial')
 if not a.execute:
  m=load(a.kit) if a.kit else {}
  before=m.get('baseline_version','1');after=m.get('candidate_version','2')
  flow=('explicit temporary trial; arm one boot; separate trial acceptance/commit required' if a.temporary_trial else 'retain permanent startup; verify complete binaries/menu; activate; owner normal restart; short verify-candidate health and separate visible confirmation')
  print('Offline plan: V'+before+' health; stage exact V'+after+' pair; freeze cleanly; switch disabled; '+flow+'. Rollback restores exact V'+before+'. No connection or restart performed.');return
 need(all((a.kit,a.output,a.ssh_socket)),'Kit, evidence and verified SSH socket required')
 manifest=load(a.kit)
 backend=Target
 companion_required=(a.phase=='activate' and manifest['format'] in V23_FORMATS) or (a.phase=='rollback' and manifest['format'] in ('supra-v24-upgrade-1','supra-v241-upgrade-1','supra-public21-upgrade-1','supra-ramp-upgrade-1',STABILITY_FORMAT,MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT))
 if companion_required:
  need(a.menu_package is not None,'This transaction requires the exact companion menu package')
  from v22_menu_install import MenuTarget
  if manifest['format'] in ('supra-v241-upgrade-1',STABILITY_FORMAT):
   from v241_menu_verify import UnchangedMenu as MenuUpgrade,load_package
  elif manifest['format'] in (RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):
   from recovery_menu_verify import UnchangedMenu as MenuUpgrade,load_package
  elif manifest['format']==HORIZONTAL_FORMAT:
   from horizontal_menu_upgrade import MenuUpgrade,load_package
  elif manifest['format']==ORGANIZED_FORMAT:
   from organized_menu_upgrade import MenuUpgrade,load_package
  elif manifest['format']==MINIMAL_FORMAT:
   from minimal_menu_upgrade import MenuUpgrade,load_package
  elif manifest['format']=='supra-ramp-upgrade-1':
   from ramp_menu_upgrade import MenuUpgrade,load_package
  elif manifest['format'] in ('supra-v24-upgrade-1','supra-public21-upgrade-1'):
   from v24_menu_upgrade import MenuUpgrade,load_package
  else:
   from v23_menu_upgrade import MenuUpgrade,load_package
  load_package(a.menu_package);backend=MenuTarget
 body=sync_support(a.kit)
 if body is not None and a.sync_tool is None and a.sync_sha256 is None:
  a.sync_tool=ROOT+'/.v2-upgrade-'+sha((a.kit/'manifest.json').read_bytes())[:16]+'/sync-qnx';a.sync_sha256=sha(body)
 else:body=None
 b=backend(Remote(a.ssh_socket,a.head),a.output,a.sync_tool,a.sync_sha256,body)
 need(b'QNX hu-omap 6.5.0' in b.run('uname -a'),'Wrong target OS')
 u=Upgrade(b,a.kit)
 # /var release is on the existing writable data filesystem; no factory /opt edits.
 result=None
 if a.phase in ('preflight','verify-v1','verify-v2','verify-baseline','verify-candidate'):result=u.preflight('v2' if a.phase in ('verify-v2','verify-candidate') else 'v1')
 elif a.phase=='verify-settings':
  need(manifest['format'] in ('supra-ramp-upgrade-1',MINIMAL_FORMAT,ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,HORIZONTAL_FORMAT,FRAME_FORMAT,RECORD_FORMAT),'Settings snapshot requires matching transaction')
  if manifest['format']==HORIZONTAL_FORMAT:from horizontal_upgrade_settings import Settings
  elif manifest['format'] in (ORGANIZED_FORMAT,RPM_DISPLAY_FORMAT,FRAME_FORMAT,RECORD_FORMAT):from organized_upgrade_settings import Settings
  elif manifest['format']==MINIMAL_FORMAT:from minimal_upgrade_settings import Settings
  else:from ramp_upgrade_settings import Settings
  result=Settings(u).verify()
 elif a.phase=='stage':u.stage_files()
 elif a.phase=='freeze':u.freeze()
 elif a.phase=='switch':u.switch('v2')
 elif a.phase=='activate':result=u.activate(MenuUpgrade(b,a.menu_package,u) if manifest['format'] in V23_FORMATS else None)
 elif a.phase=='arm':u.arm(a.temporary_trial)
 elif a.phase=='rollback':u.restore(MenuUpgrade(b,a.menu_package,u) if companion_required else None)
 elif a.phase in ('collect','collect-baseline'):u.collect('v1' if a.phase=='collect-baseline' else 'v2')
 elif a.phase=='observe':u.observe()
 elif a.phase=='shift-enabled':u.shift_enabled(a.shift_enabled)
 elif a.phase=='threshold':u.threshold(a.shift_rpm)
 elif a.phase=='dashboard':u.dashboard(a.dashboard_mode)
 elif a.phase=='preference':u.preference(a.shift_mode)
 else:u.commit(a.visual_acceptance_complete)
 print(json.dumps({'phase':a.phase,'completed':True,'kit_sha256':sha((a.kit/'manifest.json').read_bytes()),'restart_performed':False,'result':result}))
if __name__=='__main__':main()
