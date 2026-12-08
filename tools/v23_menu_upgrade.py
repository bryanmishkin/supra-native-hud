#!/usr/bin/env python3
"""Exact five-file V2.2 -> V2.3 menu replacement, with retained byte-exact rollback.

Offline by default. No remount, restart, startup, firmware or preference writes.
Run only after the independently verified HUD freeze. Never concurrent installers.
"""
import json
from v22_menu_install import FILES,DEST,PARENT,Menu,main,sha,need
BASELINE={
 'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
 'SupraV22Settings.xml':'13868273fe05f03081c5a8dbea7c756c43c9642f0757f4fae5fbcb836b2306c8',
 'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
 'SupraV22Settings_ALL_Texts.zip':'0483b651ea73cac5c1b72d7b22394eeb89e9dfeab4bba03d5fefa429f2e71b7f',
 'libSupraV22Settings.so':'f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512'}
# Pinned after the uninstrumented target build; rehearsal library is excluded.
PRODUCTION='3d9dcce5e60ddcfe0054d5261b3a0ac806d4d1ef782b3fda184d2707579855a3'
def load_package(package):
 m=json.loads((package/'menu-install.json').read_text())
 need(m.get('format')=='supra-v23-menu-upgrade-1' and m.get('destination')==DEST,'Wrong menu upgrade contract')
 need(m.get('baseline')==BASELINE and set(m['sha256'])==set(FILES),'Wrong baseline or candidate inventory')
 need(m['sha256']['libSupraV22Settings.so']==PRODUCTION,'Not the reviewed production library')
 for n,h in m['sha256'].items():need(sha((package/n).read_bytes())==h,'Changed candidate: '+n)
 for n,h in BASELINE.items():need(sha((package/'rollback'/n).read_bytes())==h,'Changed baseline: '+n)
 return m
class MenuUpgrade(Menu):
 stage_label='v23'
 baseline_label='v22'
 def load(self,package):return load_package(package)
 def baseline(self):return BASELINE
 def __init__(self,backend,package,upgrade):
  self.b=backend;self.p=package;self.u=upgrade;self.m=self.load(package)
  self.tag=sha((package/'menu-install.json').read_bytes())[:16]
  self.stage=PARENT+'/.supra-'+self.stage_label+'-menu-'+self.tag
  self.backup=PARENT+'/.supra-'+self.baseline_label+'-menu-backup-'+self.tag
  self.retired=PARENT+'/.supra-'+self.stage_label+'-menu-retired-'+self.tag
 def original(self,path):
  need(set(self.b.inventory(path))==set(FILES),'Unknown or partial original menu')
  for n,h in self.baseline().items():need(sha(self.b.regular(path+'/'+n))==h,'Changed original menu: '+n)
 def preflight(self):
  self.u.verify('v1');self.runtime();self.original(DEST)
  need(not any(self.b.exists(x) for x in (self.stage,self.backup,self.retired)),'Existing menu transaction needs review')
  return self.b.parent_evidence()
 def stage_files(self):
  self.u.verify('v1');self.runtime();self.original(DEST)
  need(not self.b.exists(self.backup) and not self.b.exists(self.retired),'Existing menu recovery needs review')
  if self.b.exists(self.stage):self.exact(self.stage);return
  self.b.parent_evidence();self.b.mkdir(self.stage)
  for n in FILES:self.b.put(self.stage+'/'+n,(self.p/n).read_bytes(),0o755 if n.endswith('.so') else 0o644)
  self.exact(self.stage);self.b.sync()
 def activate(self):
  self.u.disabled();self.u.verify('v2');self.runtime()
  need(not self.b.exists(self.retired),'Retired candidate exists')
  if self.b.exists(self.backup):
   self.original(self.backup)
   if self.b.exists(DEST):
    self.exact(DEST);need(not self.b.exists(self.stage),'Duplicate candidate');self.b.sync();return
   self.exact(self.stage)
  else:
   self.original(DEST);self.exact(self.stage)
   self.b.move_absent(DEST,self.backup);self.b.sync()
  self.b.move_absent(self.stage,DEST);self.b.sync();self.exact(DEST);self.original(self.backup)
 def rollback(self):
  self.u.disabled();self.u.verify('v1',mixed=True);self.runtime()
  if not self.b.exists(self.backup):
   self.original(DEST)
   if self.b.exists(self.retired):self.exact(self.retired)
   self.b.sync();return
  self.original(self.backup)
  if self.b.exists(DEST):
   self.exact(DEST);need(not self.b.exists(self.retired),'Duplicate retired candidate')
   self.b.move_absent(DEST,self.retired);self.b.sync()
  elif self.b.exists(self.retired):self.exact(self.retired)
  else:self.exact(self.stage) # interruption after moving baseline, before activation
  self.b.move_absent(self.backup,DEST);self.b.sync();self.original(DEST)
if __name__=='__main__':main(MenuUpgrade,load_package)
