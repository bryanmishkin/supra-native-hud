#!/usr/bin/env python3
"""Pinned repaired 2.1.1 -> minimal views candidate menu; offline by default, exact rollback."""
import json
from v22_menu_install import FILES,DEST,main,sha,need
from v23_menu_upgrade import MenuUpgrade as PreviousMenuUpgrade
from v24_menu_upgrade import CANDIDATE as BASELINE
CANDIDATE={'libSupraV22Settings.so': 'a34c2b89183b28bec432581f32c105576974e2b10e6e24ac3ebb518fb972e321', 'SupraV22Settings_ALL_Texts.zip': '4fc3c9e4944e2ad11bfcf0d0edcdaae866da2bea1db263b7831a49f5dd1c8f6d', 'SupraV22Settings_ALL_Images.zip': 'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3', 'SupraV22Settings.manifest': '97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3', 'SupraV22Settings.xml': '3aa252d3ec470030742ff541119e924fa073416a6b66b8149cba2d483333b27e'}
def load_package(package):
    m=json.loads((package/'menu-install.json').read_text())
    need(m.get('format')=='supra-minimal-menu-upgrade-1' and m.get('destination')==DEST,'Wrong minimal views menu contract')
    need(m.get('baseline')==BASELINE and m.get('sha256')==CANDIDATE,'Not the reviewed exact minimal views menu pair')
    need(m.get('instrumented') is False,'Rehearsal menu refused')
    for folder,expected in ((package,CANDIDATE),(package/'rollback',BASELINE)):
        for n,h in expected.items():
            p=folder/n
            need(not p.is_symlink() and p.is_file() and sha(p.read_bytes())==h,'Changed menu bytes: '+n)
    return m
class MenuUpgrade(PreviousMenuUpgrade):
    stage_label='minimal'
    baseline_label='release21'
    def load(self,package):return load_package(package)
    def baseline(self):return BASELINE
if __name__=='__main__':main(MenuUpgrade,load_package)
