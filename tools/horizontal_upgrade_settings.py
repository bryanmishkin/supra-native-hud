"""Preserve all settings; map only unsupported style 9 on exact 2.2 rollback."""
from organized_upgrade_settings import Settings as PreviousSettings
from v2_upgrade import ROOT,need

class Settings(PreviousSettings):
    def rollback(self):
        self.u.disabled();m=self.load();p=ROOT+'/dashboard-style'
        current=self.read(p) if self.b.exists(p) else None
        encoded=current.hex() if current is not None else None
        if encoded in self.STYLES:return
        need(current==b'9\n','Unknown style; preserve it for review')
        saved=self.u.stage+'/selected-new-style'
        if not self.b.exists(saved):self.b.put(saved,current,0o600)
        need(self.read(saved)==current,'Unknown saved appended selection');self.b.sync()
        old=m['preferences']['dashboard-style'];temp=p+'.horizontal-rollback'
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
