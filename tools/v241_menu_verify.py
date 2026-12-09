"""Read-only companion for the worker-only factory-metric correction.

The installed2.1 menu is identical for both workers. This object exposes no
menu staging, installation, activation or rollback operation.
"""
import json
from v24_menu_upgrade import CANDIDATE,FILES,DEST
from v22_menu_install import Menu,need,sha

def load_package(package):
    m=json.loads((package/'menu-install.json').read_text())
    need(m.get('format')=='supra-v241-unchanged-menu-1' and m.get('destination')==DEST,'Wrong unchanged menu contract')
    need(m.get('sha256')==CANDIDATE and m.get('instrumented') is False,'Wrong current menu identity')
    for n,h in CANDIDATE.items():
        p=package/n
        need(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,'Changed unchanged-menu file: '+n)
    return m

class UnchangedMenu:
    def __init__(self,backend,package,upgrade):
        self.b=backend;self.p=package;self.u=upgrade;self.m=load_package(package);self.backup=DEST
    runtime=Menu.runtime
    exact=Menu.exact
    verify=Menu.verify
    def original(self,path):
        need(path==DEST,'Unexpected unchanged-menu location')
        self.exact(path)
