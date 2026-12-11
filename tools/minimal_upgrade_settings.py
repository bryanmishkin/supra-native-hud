"""Bounded preference preservation for the exact minimal-modes transaction.

Only the incompatible appended style (4–8) is reverted on rollback. All other settings
remain as the owner last saved them. No defaults are written during upgrade.
"""
import json
from v2_upgrade import ROOT,TOKENS,need,sha
NAMES=('dashboard-mode','shift-mode','shift-rpm','shift-light-enabled',
       'dashboard-style','tach-color','display-profile-v21','minimal-display')
class Settings:
    STYLES=(None,'310a','320a','330a')
    def __init__(self,u):self.u=u;self.b=u.b;self.path=u.stage+'/settings-before.json'
    def read(self,p):
        # Real target uses regular-file checks; test backends disclose file models.
        b=self.b.regular(p);need(len(b)<=(4096 if p==self.path else 1024),'Oversized preference: '+p);return b
    def current(self):
        return {n:self.read(ROOT+'/'+n).hex() if self.b.exists(ROOT+'/'+n) else None for n in NAMES}
    def load(self):
        raw=self.read(self.path)
        m=json.loads(raw)
        need(m.get('format')=='supra-minimal-settings-1' and m.get('kit_sha256')==sha((self.u.kit/'manifest.json').read_bytes()),'Wrong settings snapshot owner')
        need(m.get('enabled')==TOKENS['enabled'].hex() and set(m.get('preferences',{}))==set(NAMES),'Incomplete settings snapshot')
        for v in m['preferences'].values():
            need(v is None or (isinstance(v,str) and len(v)<=2048 and bytes.fromhex(v).hex()==v),'Invalid settings snapshot')
        need(m['preferences']['dashboard-style'] in self.STYLES,'Rollback layout is not supported by the pinned baseline')
        return m
    def capture(self):
        self.u.disabled()
        if self.b.exists(self.path):self.verify();return
        self.u.verify('v1')
        need(self.read(ROOT+'/enabled')==TOKENS['enabled'],'Permanent startup missing')
        m=dict(format='supra-minimal-settings-1',kit_sha256=sha((self.u.kit/'manifest.json').read_bytes()),enabled=TOKENS['enabled'].hex(),preferences=self.current())
        need(m['preferences']['dashboard-style'] in self.STYLES,'Unknown installed baseline layout')
        raw=(json.dumps(m,sort_keys=True)+'\n').encode();need(len(raw)<=4096,'Settings snapshot exceeds bound')
        self.b.put(self.path,raw,0o600);self.b.sync();self.verify()
    def verify(self):
        m=self.load();need(self.read(ROOT+'/enabled')==TOKENS['enabled'],'Permanent startup changed')
        need(self.current()==m['preferences'],'Saved preferences changed; review before activation')
        return dict(settings_unchanged=True,permanent_startup_preserved=True,files_checked=len(NAMES))
    def rollback(self):
        self.u.disabled();m=self.load();p=ROOT+'/dashboard-style'
        current=self.read(p) if self.b.exists(p) else None
        need(current in (None,b'1\n',b'2\n',b'3\n',b'4\n',b'5\n',b'6\n',b'7\n',b'8\n'),'Unknown style; preserve it')
        if (current.hex() if current is not None else None) in self.STYLES:return
        # Preserve the unsupported owner's choice as evidence before replacement.
        saved=self.u.stage+'/selected-new-style'
        if not self.b.exists(saved):self.b.put(saved,current,0o600)
        need(self.read(saved)==current,'Unknown saved appended selection');self.b.sync()
        old=m['preferences']['dashboard-style'];temp=p+'.minimal-rollback'
        if old is None:
            need(not self.b.exists(temp),'Unexpected partial layout recovery')
            need(self.read(p)==current,'Style changed during recovery');self.b.remove(p)
        else:
            body=bytes.fromhex(old)
            if not self.b.exists(temp):self.b.put(temp,body,0o600)
            need(self.read(temp)==body,'Unknown partial layout recovery');self.b.sync()
            need(self.read(p)==current,'Style changed during recovery');self.b.replace(temp,p)
        self.b.sync()
        need((self.read(p) if self.b.exists(p) else None)==(bytes.fromhex(old) if old else None),'Layout recovery failed')
