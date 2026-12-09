#!/usr/bin/env python3
"""Pinned 2.1.0 -> Ramp candidate menu; offline by default, exact rollback."""
import json
from v22_menu_install import FILES,DEST,main,sha,need
from v23_menu_upgrade import MenuUpgrade as PreviousMenuUpgrade
from v24_menu_upgrade import CANDIDATE as BASELINE
CANDIDATE={
 'SupraV22Settings.manifest':'97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
 'SupraV22Settings.xml':'4c5771994eb9063764dbc7715f58ab87cecc0ba1a6e15e37b1824084e498181a',
 'SupraV22Settings_ALL_Images.zip':'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
 'SupraV22Settings_ALL_Texts.zip':'51be96fe0261c0ae9b125f05d8272802f8425305137f591fc18d68cfb2035e10',
 'libSupraV22Settings.so':'20f4bb702ab993013b99b1c1afe8b1394ec5e0586cac67429c2e97528f002b3d'}
def load_package(package):
    m=json.loads((package/'menu-install.json').read_text())
    need(m.get('format')=='supra-ramp-menu-upgrade-1' and m.get('destination')==DEST,'Wrong Ramp menu contract')
    need(m.get('baseline')==BASELINE and m.get('sha256')==CANDIDATE,'Not the reviewed exact Ramp menu pair')
    need(m.get('instrumented') is False,'Rehearsal menu refused')
    for folder,expected in ((package,CANDIDATE),(package/'rollback',BASELINE)):
        for n,h in expected.items():
            p=folder/n
            need(not p.is_symlink() and p.is_file() and sha(p.read_bytes())==h,'Changed menu bytes: '+n)
    return m
class MenuUpgrade(PreviousMenuUpgrade):
    stage_label='ramp'
    baseline_label='release21'
    def load(self,package):return load_package(package)
    def baseline(self):return BASELINE
if __name__=='__main__':main(MenuUpgrade,load_package)
