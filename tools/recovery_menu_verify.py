"""Read-only exact organized-menu companion; no menu writes in either direction."""
import json
from organized_menu_upgrade import CANDIDATE,FILES,DEST
from v22_menu_install import Menu,need,sha

def load_package(package):
 m=json.loads((package/'menu-install.json').read_text())
 need(m.get('format')=='supra-organized-unchanged-menu-1' and m.get('destination')==DEST,'Wrong unchanged organized-menu contract')
 need(m.get('sha256')==CANDIDATE and m.get('instrumented') is False,'Wrong installed organized menu')
 for n,h in CANDIDATE.items():
  p=package/n;need(p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,'Changed installed-menu bytes: '+n)
 return m
class UnchangedMenu:
 def __init__(self,backend,package,upgrade):
  self.b=backend;self.p=package;self.u=upgrade;self.m=load_package(package);self.backup=DEST
 runtime=Menu.runtime
 exact=Menu.exact
 verify=Menu.verify
 def original(self,path):
  need(path==DEST,'Unexpected unchanged-menu location');self.exact(path)
