#!/usr/bin/env python3
"""Exact organized menu to nine-view menu, with byte-exact rollback; offline default."""
import json
from v22_menu_install import FILES,DEST,main,sha,need
from v23_menu_upgrade import MenuUpgrade as PreviousMenuUpgrade
from organized_menu_upgrade import CANDIDATE as BASELINE

CANDIDATE={
 'libSupraV22Settings.so':'353f65b261784359f1b6e3d8c88c15f8913cbdeb1bd51e68fd67a7f016895152',
 'SupraV22Settings_ALL_Texts.zip':'c58abe43c110c07dcf46eaa1bb21fd8204909d9c36b99dccc781b93bb152e711',
 'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
 'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
 'SupraV22Settings.xml':'a2bd4eb822df1f1d1c624b7df70870b7ff7066410819ecaac4509f6f9ec2468a',
}

def load_package(package):
 m=json.loads((package/'menu-install.json').read_text())
 need(m.get('format')=='supra-horizontal-menu-upgrade-1' and m.get('destination')==DEST,'Wrong horizontal menu contract')
 need(m.get('baseline')==BASELINE and m.get('sha256')==CANDIDATE,'Not the reviewed exact menu pair')
 need(m.get('instrumented') is False,'Rehearsal menu refused')
 for folder,expected in ((package,CANDIDATE),(package/'rollback',BASELINE)):
  for n,h in expected.items():
   p=folder/n;need(not p.is_symlink() and p.is_file() and sha(p.read_bytes())==h,'Changed menu bytes: '+n)
 return m

class MenuUpgrade(PreviousMenuUpgrade):
 stage_label='horizontal'
 baseline_label='organized-rpm-display'
 def load(self,package):return load_package(package)
 def baseline(self):return BASELINE

if __name__=='__main__':main(MenuUpgrade,load_package)
