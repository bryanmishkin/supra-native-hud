#!/usr/bin/env python3
"""Exact dual-display application/menu transaction; offline unless --execute.

Uses normal boot and the existing factory hook. Never starts a fresh supervisor
on an unobserved midstream connection. No firmware, startup or settings rewrite.
"""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from v2_upgrade import Upgrade as Previous, ROOT, STATE, NAMES, MARK, TOKENS, need,sha,sync_support
from recovery_records_upgrade_contract import installed_contract
from horizontal_upgrade_settings import Settings
from v22_menu_install import MenuTarget,DEST,FILES
from v23_menu_upgrade import MenuUpgrade as PreviousMenu
from organized_menu_upgrade import CANDIDATE as MENU_BASELINE
from run_v1_validation import Remote
from dual_display_20261212.trial_qualification import require_execution_ready
FORMAT='supra-dual-display-upgrade-1'
PAIR={'supra-resident-qnx':'22c663b9d272690962fa69e666fc3809adf57eb3d24e9cc51f6f4fa5277163ba',
      'supra-standalone-parked-qnx':'8955aa21b2cb372a3f8f81fb37416952ddd67cfa898d43859c653bc42cede18d'}
HELPER='supra-cluster-producer-qnx'
HELPER_HASH='017f13dad0586979a678a12b49fe9522fe646a215855e885468a3359b2f20b78'
TRIAL_TOKEN=b'SUPRA-DUAL-BOOT-TRIAL-1\n120\n'
TRIAL_NAMES=('dual-trial-request','dual-trial-consumed','dual-trial-request.new')
MENU={'libSupraV22Settings.so':'6de9f4b15f33a1e1cb9949e02a9a66d33f4f459c320d01a6c2658fa0656afb17',
      'SupraV22Settings_ALL_Texts.zip':'209db69617036b11fccdf577cdc176268114ccddb810cf525e4a7ced095346b3',
      'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
      'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
      'SupraV22Settings.xml':'a48853eab10f7e3b06665ab1ceb9f38fdae22a5d233deed06d9749ffc601d034'}
def load(kit):
 m=json.loads((kit/'manifest.json').read_text());h,p=installed_contract()
 need(m.get('format')==FORMAT and m.get('baseline_version')=='2.4.6-frame-stability','Wrong dual upgrade baseline')
 need(m.get('v1')==h and m.get('paths')==p and m.get('v2')==PAIR,'Changed pinned runtime contract')
 need(m.get('helper')=={'name':HELPER,'sha256':HELPER_HASH,'baseline':'absent'},'Changed helper ownership')
 for v,hashes in [('v1',{n:h[n] for n in NAMES}),('v2',dict(PAIR,**{HELPER:HELPER_HASH}))]:
  for n,d in hashes.items():
   f=kit/v/n;need(f.is_file() and not f.is_symlink() and sha(f.read_bytes())==d,'Changed packaged component: '+n)
 return m
class Upgrade(Previous):
 def __init__(self,backend,kit):
  self.b=backend;self.kit=kit;self.m=load(kit);self.stage=ROOT+'/.dual-upgrade-'+sha((kit/'manifest.json').read_bytes())[:16]
 def verify(self,version,mixed=False):
  super().verify(version,mixed)
  p=ROOT+'/'+HELPER
  if self.b.exists(p):
   need(version=='v2' or mixed,'Unexpected helper on installed 2.2 baseline')
   need(sha(self.b.regular(p))==HELPER_HASH,'Unknown helper; preserve it')
  else:need(version=='v1' or mixed,'Missing cluster helper')
 def collect(self,version='v2'):
  super().collect(version)
  retained=[]
  names=['dashboard-mode','shift-mode','shift-rpm','shift-light-enabled','dashboard-style','tach-color','display-profile-v21','minimal-display','cluster-display','fault-first.json','last-resident.status']
  names+=['fault-recent-%d.json'%i for i in range(4)]
  names+=['dual-trial-evidence/'+n for n in ('events.jsonl','result.json','resident.jsonl','worker.jsonl','producer.jsonl')]
  names+=list(TRIAL_NAMES)
  names+=['trips-v22/index']+['trips-v22/trip-%d%s'%(i,s) for i in range(16) for s in ('.start.json','.previous.jsonl','.jsonl','.critical.previous.jsonl','.critical.jsonl')]
  for n in names:
   if self.b.exists(ROOT+'/'+n):self.b.regular(ROOT+'/'+n);retained.append(n)
  return dict(version=version,retained=retained,missing_are_not_proof_of_clean_shutdown=True)
 def stage_files(self):
  self.preflight('v1')
  if self.b.exists(self.stage):self.staged();self.b.sync();return
  self.b.mkdir(self.stage)
  for v,names in [('v1',NAMES),('v2',NAMES+(HELPER,))]:
   self.b.mkdir(self.stage+'/'+v)
   for n in names:self.b.put(self.stage+'/'+v+'/'+n,(self.kit/v/n).read_bytes(),0o700)
  self.b.put(self.stage+'/manifest.json',(self.kit/'manifest.json').read_bytes(),0o600);self.b.sync();self.staged()
 def staged(self):
  super().staged()
  need(sha(self.b.regular(self.stage+'/v2/'+HELPER))==HELPER_HASH,'Staged helper changed')
 def switch(self,version):
  self.staged();self.disabled();self.verify('v1',mixed=True);self.trial_markers()
  p=ROOT+'/'+HELPER;tmp=p+'.dual-new'
  if self.b.exists(tmp):
   need(sha(self.b.regular(tmp))==HELPER_HASH,'Unknown partial helper')
  if version=='v2':Settings(self).capture()
  if self.b.exists(tmp):self.b.remove(tmp)
  if version=='v2' and not self.b.exists(p):
   self.b.put(tmp,(self.kit/'v2'/HELPER).read_bytes(),0o700);self.b.sync();self.b.replace(tmp,p);self.b.sync()
  if version=='v1' and self.b.exists(p):
   need(self.b.read(ROOT+'/last-resident.status')==b'STOPPED\ncleanup_proven=true\n','Unknown owned cleanup')
   need(sha(self.b.regular(p))==HELPER_HASH,'Unknown helper before removal');self.b.remove(p);self.b.sync()
  super().switch(version)
  if version=='v1':
   # Baseline executable is verified while the transaction still inhibits
   # startup. Remove only our exact markers before releasing that inhibition.
   self.verify('v1');self.disabled();self.trial_markers()
   for n in TRIAL_NAMES:
    if self.b.exists(ROOT+'/'+n):self.b.remove(ROOT+'/'+n);self.b.sync()
 def activate(self,companion=None):
  need(not any(self.b.exists(ROOT+'/'+n) for n in TRIAL_NAMES),'Pending normal-boot trial; do not make it permanent')
  return self._activate(companion)
 def _activate(self,companion):
  need(companion is not None and companion.u is self,'Exact dual menu companion required')
  companion.verify();companion.original(companion.backup)
  need(b'rdonly' in self.b.run('df -g /fs/sda0'),'Restore menu read-only protection first')
  if self.b.exists(ROOT+'/disabled'):Settings(self).verify()
  return super().activate()
 def trial_markers(self):
  for n in TRIAL_NAMES:
   p=ROOT+'/'+n
   if self.b.exists(p):need(self.b.regular(p)==TRIAL_TOKEN,'Unknown trial marker; preserve '+n)
 def trial_cleanup(self):
  self.trial_markers()
  if not self.b.exists(ROOT+'/dual-trial-consumed'):return
  # A pre-upgrade STOPPED file cannot certify a later consumed trial.
  path=ROOT+'/dual-trial-evidence/result.json'
  need(self.b.exists(path),'Consumed trial has no completion record; preserve state')
  try:r=json.loads(self.b.regular(path))
  except (ValueError,TypeError):raise ValueError('Invalid trial completion record; preserve state')
  need(isinstance(r,dict) and r.get('schema')==1 and r.get('limit_seconds')==120 and r.get('grace_ms')==8000 and
       all(r.get(k) is True for k in ('owned_session','process_group_gone','native_cleanup_recorded','evidence_complete','request_consumed')) and
       r.get('forced_exit') is False and r.get('wait_status')==0 and r.get('permanent_enable_modified') is False,
       'Trial did not establish owned cleanup; no automatic rollback')
 def activate_trial(self,companion=None):
  # Same original normal-boot gates, with an opt-in bound in our own resident.
  # Establish the durable request before removing the transaction inhibition.
  self.staged();self.verify('v2');self.trial_markers()
  need(not self.b.exists(ROOT+'/dual-trial-consumed'),'A consumed trial cannot be repeated')
  need(not self.b.exists(ROOT+'/dual-trial-evidence'),'Preserve prior trial evidence before a new trial')
  need(companion is not None and companion.u is self,'Exact dual menu companion required')
  companion.verify();companion.original(companion.backup)
  need(b'rdonly' in self.b.run('df -g /fs/sda0'),'Restore menu read-only protection first')
  request=ROOT+'/dual-trial-request';temp=request+'.new'
  if not self.b.exists(request):
   self.disabled();Settings(self).verify()
   if not self.b.exists(temp):self.b.put(temp,TRIAL_TOKEN,0o600)
   self.b.sync();self.disabled();self.b.replace(temp,request);self.b.sync()
  else:need(not self.b.exists(temp),'Unexpected partial trial request')
  r=self._activate(companion)
  return dict(r,normal_boot_trial=True,limit_seconds=120,automatic_restore=False)
 def restore(self,companion=None):
  need(companion is not None and companion.u is self,'Restore exact 2.2 menu first')
  self.trial_cleanup()
  self.disabled();companion.runtime();companion.original(DEST)
  need(b'rdonly' in self.b.run('df -g /fs/sda0'),'Restore menu read-only protection first')
  Settings(self).rollback();return super().restore()
 def arm(self,temporary_trial=False):raise ValueError('Do not consume permanent startup; use normal-boot activation')
class MenuUpgrade(PreviousMenu):
 stage_label='dual';baseline_label='public22'
 def baseline(self):return MENU_BASELINE
 def clean(self):need(self.b.read(ROOT+'/last-resident.status')==b'STOPPED\ncleanup_proven=true\n','Uncertain process cleanup; do not change the active menu')
 def activate(self):self.clean();return super().activate()
 def rollback(self):self.clean();self.u.trial_cleanup();return super().rollback()
 def load(self,package):
  m=json.loads((package/'menu-install.json').read_text())
  need(m.get('format')=='supra-dual-menu-upgrade-1' and m.get('destination')==DEST,'Wrong dual menu destination')
  need(m.get('baseline')==MENU_BASELINE and m.get('sha256')==MENU and m.get('instrumented') is False,'Changed production menu contract')
  for folder,expected in ((package,MENU),(package/'rollback',MENU_BASELINE)):
   for n,h in expected.items():
    f=folder/n;need(f.is_file() and not f.is_symlink() and sha(f.read_bytes())==h,'Changed menu bytes: '+n)
  return m
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('phase',choices=('preflight','collect','collect-trial','stage','freeze','switch','menu-stage','menu-activate','menu-rollback','activate','activate-trial','rollback','verify-candidate'))
 p.add_argument('--kit',type=Path,required=True);p.add_argument('--execute',action='store_true');p.add_argument('--output',type=Path);p.add_argument('--ssh-socket',type=Path);p.add_argument('--head',default='169.254.199.119');p.add_argument('--writable-plugin-storage-reviewed',action='store_true')
 a=p.parse_args();hud=a.kit/'hud-upgrade';menu=a.kit/'menu-upgrade';m=load(hud)
 if not a.execute:print(json.dumps(dict(phase=a.phase,offline=True,normal_restart_required=True,permanent_enable_preserved=True,firmware_change=False,startup_configuration_change=False,installation_ready=m.get('installation_ready',False))));return
 require_execution_ready(hud,m,MENU,a.phase)
 need(a.output and not a.output.exists() and a.ssh_socket,'New evidence output and existing authenticated connection required')
 if a.phase in ('menu-stage','menu-activate','menu-rollback'):need(a.writable_plugin_storage_reviewed,'Fresh mount/permission review required; tool never remounts')
 body=sync_support(hud);need(body is not None,'Pinned target sync helper required')
 stage=ROOT+'/.dual-upgrade-'+sha((hud/'manifest.json').read_bytes())[:16]
 b=MenuTarget(Remote(a.ssh_socket,a.head),a.output,stage+'/sync-qnx',sha(body),body)
 u=Upgrade(b,hud);c=MenuUpgrade(b,menu,u)
 if a.phase=='preflight':r=u.preflight('v1');c.preflight()
 elif a.phase=='collect':r=u.collect('v1')
 elif a.phase=='collect-trial':r=u.collect('v2')
 elif a.phase=='stage':r=u.stage_files()
 elif a.phase=='freeze':r=u.freeze()
 elif a.phase=='switch':r=u.switch('v2')
 elif a.phase=='menu-stage':r=c.stage_files()
 elif a.phase=='menu-activate':r=c.activate()
 elif a.phase=='menu-rollback':r=c.rollback()
 elif a.phase=='activate':r=u.activate(c)
 elif a.phase=='activate-trial':r=u.activate_trial(c)
 elif a.phase=='rollback':r=u.restore(c)
 else:r=u.preflight('v2')
 print(json.dumps(dict(phase=a.phase,result=r,performed_restart=False)))
if __name__=='__main__':main()
