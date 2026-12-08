#!/usr/bin/env python3
"""Separate, exact-owned native menu transaction. Default is an offline plan.

Never remounts, changes startup/coding, restarts services or clears HUD faults.
Activation requires the existing V2.2 upgrade's verified inhibited state.
Rollback removes discovery by renaming only the complete verified package out
of Plugins; it retains the retired files and all preferences for recovery.
"""
import argparse, hashlib, json, shlex
from pathlib import Path
from v2_upgrade import Upgrade, Target, sync_support, sha, need, ROOT
from run_v1_validation import Remote

PARENT='/opt/hmi/ID5/data/ro'
DEST=PARENT+'/Plugins/SupraV22Settings'
FILES=('SupraV22Settings.manifest','SupraV22Settings.xml','SupraV22Settings_ALL_Images.zip',
       'SupraV22Settings_ALL_Texts.zip','libSupraV22Settings.so')
PRODUCTION='f3bc8195f1c62855fcb3608be58975d8639e4bf69b612fd89ab5896bbfce2512'
FRAMEWORK='ef2488b007d592301d8f21d9aa60771ad552d06b5e97c29e7813e3946644d820'
HMI='fe770d1957fdfcd250d1f8cf7fba0e9a7c25e8c053e59f04f3274055fedda935'

def load_package(package):
    m=json.loads((package/'menu-install.json').read_text())
    need(m['format']=='supra-v22-menu-1' and m['destination']==DEST,'Unexpected menu contract')
    need(set(m['sha256'])==set(FILES),'Unexpected menu inventory')
    need(m['sha256']['libSupraV22Settings.so']==PRODUCTION,'Not the reviewed uninstrumented production library')
    for name,value in m['sha256'].items(): need(sha((package/name).read_bytes())==value,'Changed menu file: '+name)
    return m

class Menu:
    def __init__(self,backend,package,upgrade):
        self.b=backend; self.p=package; self.u=upgrade; self.m=load_package(package)
        self.tag=sha((package/'menu-install.json').read_bytes())[:16]
        self.stage=PARENT+'/.supra-v22-menu-'+self.tag
        self.retired=PARENT+'/.supra-v22-menu-retired-'+self.tag
    def exact(self,path):
        need(set(self.b.inventory(path))==set(FILES),'Unknown or partial menu directory; preserve it')
        for n,d in self.m['sha256'].items(): need(sha(self.b.regular(path+'/'+n))==d,'Changed menu file: '+n)
    def runtime(self):
        for p,h in (('/opt/hmi/ID5/bin/HmiMain3D',HMI),('/opt/hmi/ID5/lib/libAppFramework.A.so',FRAMEWORK)):
            need(sha(self.b.regular(p))==h,'Runtime identity differs: '+p)
    def preflight(self):
        self.u.verify('v1'); self.runtime()
        need(not any(self.b.exists(x) for x in (DEST,self.stage,self.retired)),'Existing menu transaction needs review')
        return self.b.parent_evidence()
    def stage_files(self):
        self.u.verify('v1'); self.runtime()
        need(not self.b.exists(DEST) and not self.b.exists(self.retired),'Live/retired menu exists')
        if self.b.exists(self.stage): self.exact(self.stage); return
        self.b.parent_evidence(); self.b.mkdir(self.stage)
        for n in FILES: self.b.put(self.stage+'/'+n,(self.p/n).read_bytes(),0o755 if n.endswith('.so') else 0o644)
        self.exact(self.stage); self.b.sync()
    def activate(self):
        self.u.disabled(); self.u.verify('v2'); self.runtime()
        need(not self.b.exists(self.retired),'Retired package exists')
        if self.b.exists(DEST):
            need(not self.b.exists(self.stage),'Ambiguous duplicate package'); self.exact(DEST); self.b.sync(); return
        self.exact(self.stage)
        # Factory cars may not have the optional discovery directory yet.
        # Create only that exact directory; never follow a substituted symlink.
        parent=PARENT+'/Plugins'
        if not self.b.exists(parent): self.b.mkdir(parent); self.b.sync()
        self.b.inventory(parent)
        self.b.move_absent(self.stage,DEST); self.b.sync(); self.exact(DEST)
    def rollback(self):
        # The caller freezes/collects with the tested HUD transaction first.
        self.u.disabled(); self.u.verify('v1',mixed=True)
        if self.b.exists(self.retired):
            need(not self.b.exists(DEST),'Ambiguous live and retired package'); self.exact(self.retired); self.b.sync(); return
        self.exact(DEST); self.b.move_absent(DEST,self.retired); self.b.sync()
        need(not self.b.exists(DEST),'Menu remains discoverable'); self.exact(self.retired)
    def verify(self): self.u.verify('v2'); self.runtime(); self.exact(DEST)

class MenuTarget(Target):
    def mkdir(self,p): self.run('umask 022; mkdir '+shlex.quote(p))
    def exists(self,p):
        q=shlex.quote(p)
        return self.run('if [ -e '+q+' ] || [ -L '+q+' ]; then echo yes; else echo no; fi').strip()==b'yes'
    def regular(self,p):
        q=shlex.quote(p); return self.run('[ -f '+q+' ] && [ ! -L '+q+' ] && cat '+q)
    def inventory(self,p):
        q=shlex.quote(p)
        cmd='[ -d '+q+' ] && [ ! -L '+q+' ] || exit 1; for f in '+q+'/* '+q+'/.[!.]* '+q+'/..?*; do [ -e "$f" ] || [ -L "$f" ] || continue; echo "${f##*/}"; done'
        return self.run(cmd).decode('ascii').splitlines()
    def move_absent(self,a,b):
        # Only one authorized installer may manipulate this package. QNX mv
        # lacks Linux renameat2(NOREPLACE); the check is not a cross-process lock.
        x,y=shlex.quote(a),shlex.quote(b)
        self.run('[ ! -e '+y+' ] && [ ! -L '+y+' ] && mv '+x+' '+y)
    def parent_evidence(self):
        return self.run('set -e; uname -a; pidin users; mount; df -k /opt/hmi/ID5/data/ro /var/opt/supra-hud/v1; df -g /fs/sda0; ls -ldn /opt/hmi/ID5/data/ro /var/opt/supra-hud/v1; if [ -e /opt/hmi/ID5/data/ro/Plugins ] || [ -L /opt/hmi/ID5/data/ro/Plugins ]; then [ -d /opt/hmi/ID5/data/ro/Plugins ] && [ ! -L /opt/hmi/ID5/data/ro/Plugins ]; ls -ldn /opt/hmi/ID5/data/ro/Plugins; else echo Plugins-absent; fi; cd /opt/hmi/ID5/data/ro; pwd -P')

def main(menu_class=Menu, package_loader=load_package):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase',choices=('preflight','stage','activate','verify','rollback'))
    p.add_argument('--package',type=Path,required=True); p.add_argument('--hud-kit',type=Path,required=True)
    p.add_argument('--execute',action='store_true'); p.add_argument('--output',type=Path)
    p.add_argument('--ssh-socket',type=Path); p.add_argument('--head',default='169.254.199.119')
    p.add_argument('--writable-plugin-storage-reviewed',action='store_true')
    a=p.parse_args(); package_manifest=package_loader(a.package)
    if not a.execute:
        print(json.dumps(dict(phase=a.phase,offline=True,destination=DEST,files=FILES,
            remount=False,restart=False,startup_change=False,rollback=package_manifest.get('rollback','Exact-owned rename out of Plugins; retain files and preferences; separately restore repaired V2.1 pair.')))); return
    need(a.output and a.ssh_socket,'Existing verified connection and new evidence directory required')
    need(not a.output.exists(),'Evidence directory must be new')
    if a.phase in ('stage','activate','rollback'): need(a.writable_plugin_storage_reviewed,'Review fresh mount/space/parent evidence first; this tool never remounts')
    body=sync_support(a.hud_kit); need(body is not None,'Pinned sync helper required')
    sync=ROOT+'/.v2-upgrade-'+sha((a.hud_kit/'manifest.json').read_bytes())[:16]+'/sync-qnx'
    b=MenuTarget(Remote(a.ssh_socket,a.head),a.output,sync,sha(body),body)
    u=Upgrade(b,a.hud_kit); m=menu_class(b,a.package,u)
    if a.phase=='preflight':m.preflight()
    elif a.phase=='stage':m.stage_files()
    elif a.phase=='activate':m.activate()
    elif a.phase=='rollback':m.rollback()
    else:m.verify()
    print(json.dumps(dict(completed=a.phase,restart=False)))

if __name__=='__main__':main()
