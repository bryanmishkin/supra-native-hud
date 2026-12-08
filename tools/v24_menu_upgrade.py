#!/usr/bin/env python3
"""Pinned public2.0.1 -> public2.1 candidate menu; offline by default.

Reuses the established five-file transaction. No remount, restart, startup or
preference changes. Exact old menu must be restored before HUD rollback.
"""
import json
from v22_menu_install import FILES,DEST,main,sha,need
from v23_menu_upgrade import MenuUpgrade as PreviousMenuUpgrade

BASELINE={
 'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
 'SupraV22Settings.xml':'9ea1eb7b428c4f334df4f2780b8f3461f09c278e08540e3dabffe641030da9e1',
 'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
 'SupraV22Settings_ALL_Texts.zip':'b999d7fefb279d89e3893fb04f0931e6660043faf92c907757acec85bba4ed30',
 'libSupraV22Settings.so':'3d9dcce5e60ddcfe0054d5261b3a0ac806d4d1ef782b3fda184d2707579855a3'}
CANDIDATE={
 'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
 'SupraV22Settings.xml':'33bd936eeae1dda17d12dec4c425b6a088567d13a572d5ddf8c2495697544835',
 'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
 'SupraV22Settings_ALL_Texts.zip':'682e2695cf3684593d79d4bee90f2518d4fe97176ca4ae3fe4756622b84352d5',
 'libSupraV22Settings.so':'00106ef7ed7999c6b5cc3683eabec4a72f1715927b2868e9b6e44c327c79bbce'}

def load_package(package):
 m=json.loads((package/'menu-install.json').read_text())
 need(m.get('format')=='supra-v24-menu-upgrade-1' and m.get('destination')==DEST,'Wrong public2.1 menu contract')
 need(m.get('baseline')==BASELINE and m.get('sha256')==CANDIDATE,'Not the reviewed exact menu pair')
 need(m.get('instrumented') is False,'Rehearsal menus are not installable')
 for folder,expected in ((package,CANDIDATE),(package/'rollback',BASELINE)):
  for n,h in expected.items():
   p=folder/n
   need(not p.is_symlink() and p.is_file() and sha(p.read_bytes())==h,'Changed menu bytes: '+n)
 return m

class MenuUpgrade(PreviousMenuUpgrade):
 stage_label='v24'
 baseline_label='v231'
 def load(self,package):return load_package(package)
 def baseline(self):return BASELINE

if __name__=='__main__':main(MenuUpgrade,load_package)
