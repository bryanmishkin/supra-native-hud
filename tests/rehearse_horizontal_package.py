#!/usr/bin/env python3
"""Actual pinned Horizontal bar + gear package on a real host filesystem; no target connection.

Process stop/health, runtime-library match and mount permissions are modeled.
Exact worker/menu hashes, preferences and production transactions execute.
"""
import argparse,json,shutil,sys,tempfile,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from v2_upgrade import Upgrade,ROOT,STATE,TOKENS,MARK,NAMES,load
from horizontal_menu_upgrade import MenuUpgrade,DEST,FILES
from horizontal_upgrade_settings import Settings
from horizontal_upgrade_contract import REVISION
from verify_installed_v241_handoff_baseline import PRESERVED

class Disk:
    def __init__(self,root):self.root=root;self.writes=0;self.cut=None;self.when='before';self.events=[];self.protected={}
    def p(self,p):return self.root/p.lstrip('/')
    def read(self,p):return self.regular(p)
    def regular(self,p):
        f=self.p(p)
        if not f.is_file() or f.is_symlink():raise ValueError('Expected regular file')
        return f.read_bytes()
    def exists(self,p):return self.p(p).exists() or self.p(p).is_symlink()
    def mutate(self,name,args,fn):
        self.check_protected()
        self.writes+=1;self.events.append((name,*args))
        if self.cut==self.writes and self.when=='before':raise OSError('modeled interruption before '+name)
        fn()
        self.check_protected()
        if self.cut==self.writes and self.when=='after':raise OSError('modeled lost reply after '+name)
    def protect(self,paths):
        for p in paths:
            st=self.p(p).stat()
            self.protected[p]=(self.regular(p),st.st_ino,st.st_mtime_ns,st.st_mode)
    def check_protected(self):
        for p,expected in self.protected.items():
            st=self.p(p).stat()
            assert (self.regular(p),st.st_ino,st.st_mtime_ns,st.st_mode)==expected, 'Preserved file changed: '+p
    def mkdir(self,p):self.mutate('mkdir',(p,),lambda:self.p(p).mkdir(mode=0o700))
    def put(self,p,data,mode):
        def write():
            with self.p(p).open('xb') as f:f.write(data)
            self.p(p).chmod(mode)
        self.mutate('put',(p,),write)
    def replace(self,a,b):self.mutate('replace',(a,b),lambda:self.p(a).replace(self.p(b)))
    def remove(self,p):self.mutate('remove',(p,),lambda:self.p(p).unlink())
    def sync(self):self.mutate('sync',(),lambda:None)
    def move_absent(self,a,b):
        if self.exists(b):raise ValueError('Destination already exists')
        self.mutate('move_absent',(a,b),lambda:self.p(a).rename(self.p(b)))
    def inventory(self,p):
        if not self.p(p).is_dir() or self.p(p).is_symlink():raise ValueError('Expected directory')
        return [x.name for x in self.p(p).iterdir()]
    def parent_evidence(self):return b'host rehearsal only'
    def run(self,c):
        if c!='df -g /fs/sda0':raise ValueError('Unexpected modeled command')
        return b'rdonly'
    def stop(self):self.p(ROOT+'/last-resident.status').write_bytes(b'STOPPED\ncleanup_proven=true\n')
    def wait(self):
        beat=int(self.read(STATE+'/heartbeat'))+1000
        self.p(STATE+'/heartbeat').write_text(str(beat));self.p(STATE+'/active.jsonl').write_text(json.dumps({'sample_ms':beat-10})+'\n')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--kit',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--preferences',type=Path);p.add_argument('--old-kit',type=Path);a=p.parse_args()
    if a.output.exists():raise ValueError('Refuse existing rehearsal output')
    a.output.mkdir(parents=True);kit=a.kit.resolve();m=load(kit/'hud-upgrade')
    assert m.get('baseline_revision')==REVISION and m['preserved_components']=={n:h for n,h in PRESERVED.items() if n not in NAMES}
    protected=[ROOT+'/enabled',m['paths'][NAMES[0]]]+[v for n,v in m['paths'].items() if n not in NAMES]
    def pair(b):
        u=Upgrade(b,kit/'hud-upgrade');menu=MenuUpgrade(b,kit/'menu-upgrade',u)
        menu.runtime=lambda:None # disclosed boundary; native runtime already qualified separately
        return u,menu
    base=a.output/'baseline';b=Disk(base)
    for n,path in m['paths'].items():b.p(path).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(kit/'hud-upgrade/v1'/n,b.p(path))
    b.p(STATE).mkdir(parents=True);b.p(ROOT+'/enabled').write_bytes(TOKENS['enabled'])
    preferences={'dashboard-mode':b'on\n','shift-mode':b'flash\n','shift-rpm':b'6700\n','shift-light-enabled':b'on\n','dashboard-style':b'3\n','tach-color':b'5\n','display-profile-v21':b'SUPRA-DISPLAY-21\ncolor=12\nslots=0,5,6,7,4\nwarnings=4,7,6\n'}
    preferences['minimal-display']=None
    if a.preferences:
        saved=json.loads(a.preferences.read_text());assert set(saved['preferences'])==set(preferences)
        preferences={n:bytes.fromhex(v) if v is not None else None for n,v in saved['preferences'].items()}
    for n,data in preferences.items():
        if data is not None:b.p(ROOT+'/'+n).write_bytes(data)
    b.p(STATE+'/acceptance.json').write_text(json.dumps(dict(worker_running=True,quarantined=False,available=True,worker_starts=1,uptime_ms=1000)))
    b.p(STATE+'/heartbeat').write_text('1010');b.p(STATE+'/active.jsonl').write_text('{"sample_ms":1000}\n')
    b.p(DEST).mkdir(parents=True)
    for n in FILES:shutil.copyfile(kit/'menu-upgrade/rollback'/n,b.p(DEST+'/'+n))
    other=b.p(DEST).parent/'Factory';other.mkdir();(other/'preserve').write_bytes(b'unrelated factory plugin')
    b.protect(protected);u,menu=pair(b);u.stage_files();menu.stage_files();u.freeze()
    b.events=[];b.writes=0
    def forward(u,menu):u.switch('v2');menu.activate();u.activate(menu)
    def backward(u,menu):menu.rollback();u.restore(menu)
    report={'scope':__doc__,'kit_sha256':hashlib.sha256((kit/'hud-upgrade/manifest.json').read_bytes()).hexdigest(),'cases':[],
            'baseline_revision':REVISION,'preserved_components':m['preserved_components'],'original_files_guarded_at_every_mutation':len(protected),
            'retained_owner_preferences':bool(a.preferences),'preference_sha256':{n:hashlib.sha256(v).hexdigest() if v is not None else None for n,v in preferences.items()}}
    later={'minimal-display':b'SUPRA-MINIMAL-1\nbrightness=75\ncolors=6,12,6\nlimit_mph=75\nhalf_ms=1000\npulses=3\n','tach-color':b'8\n','shift-rpm':b'6500\n','shift-light-enabled':b'off\n',
           'display-profile-v21':b'SUPRA-DISPLAY-21\ncolor=8\nslots=9,8,7,6,4\nwarnings=3,5,6\n'}
    for branch in ('forward','rollback'):
        source=base if branch=='forward' else a.output/'rollback-start'
        if branch=='rollback':
            shutil.copytree(base,source);b=Disk(source);b.protect(protected);u,menu=pair(b);forward(u,menu)
            b.p(ROOT+'/dashboard-style').write_bytes(b'9\n')
            for n,data in later.items():b.p(ROOT+'/'+n).write_bytes(data)
            u.freeze()
        action=forward if branch=='forward' else backward
        with tempfile.TemporaryDirectory(dir=a.output) as d:
            target=Path(d)/'live';shutil.copytree(source,target);b=Disk(target);b.protect(protected+[ROOT+'/'+n for n in preferences if b.exists(ROOT+'/'+n) and not (branch=='rollback' and n=='dashboard-style')]);u,menu=pair(b);action(u,menu);count=b.writes
        for when in ('before','after'):
            for cut in range(1,count+1):
                with tempfile.TemporaryDirectory(dir=a.output) as d:
                    target=Path(d)/'live';shutil.copytree(source,target);b=Disk(target);b.protect(protected+[ROOT+'/'+n for n in preferences if b.exists(ROOT+'/'+n) and not (branch=='rollback' and n=='dashboard-style')]);u,menu=pair(b)
                    enable=b.p(ROOT+'/enabled').stat();b.when=when;b.cut=cut
                    try:action(u,menu)
                    except OSError as e:failure=str(e)
                    else:raise AssertionError('Requested interruption not reached')
                    assert b.read(ROOT+'/enabled')==TOKENS['enabled'] and not b.exists(ROOT+'/armed')
                    b.cut=None
                    if branch=='forward':
                        if b.exists(ROOT+'/disabled'):forward(u,menu)
                        else:u.activate(menu)
                        u.verify('v2');menu.verify();Settings(u).verify()
                    else:
                        if b.exists(ROOT+'/disabled'):backward(u,menu)
                        u.verify('v1');menu.original(DEST)
                        assert (b.read(ROOT+'/dashboard-style') if b.exists(ROOT+'/dashboard-style') else None)==preferences['dashboard-style']
                        assert b.read(u.stage+'/selected-new-style')==b'9\n'
                    assert not b.exists(ROOT+'/disabled')
                    after=b.p(ROOT+'/enabled').stat();assert (enable.st_ino,enable.st_mtime_ns,enable.st_mode)==(after.st_ino,after.st_mtime_ns,after.st_mode)
                    for n,expected in preferences.items():
                        if branch=='rollback' and n in later:expected=later[n]
                        if branch=='rollback' and n=='dashboard-style':expected=preferences[n]
                        assert (b.read(ROOT+'/'+n) if b.exists(ROOT+'/'+n) else None)==expected
                    if branch=='rollback':assert b.read(ROOT+'/minimal-display')==later['minimal-display']
                    assert (b.p(DEST).parent/'Factory/preserve').read_bytes()==b'unrelated factory plugin'
                    b.check_protected()
                    report['cases'].append(dict(branch=branch,when=when,cut=cut,failure=failure,recovered=True,enable_inode_unchanged=True,handoff_bytes_and_inodes_unchanged=True))
    if a.old_kit:
        report['old_baseline_refusals']=[]
        for name in NAMES:
            with tempfile.TemporaryDirectory(dir=a.output) as d:
                target=Path(d)/'live';shutil.copytree(base,target);b=Disk(target);u,menu=pair(b)
                b.p(m['paths'][name]).write_bytes((a.old_kit/'hud-upgrade/v1'/name).read_bytes())
                try:u.switch('v2')
                except ValueError:pass
                else:raise AssertionError('Old handoff artifact was accepted')
                assert b.writes==0 and b.read(ROOT+'/disabled')==MARK
                report['old_baseline_refusals'].append(dict(component=name,rejected_before_writes=True))
    # Run the packaged CLI from outside the checkout with no execute flag.
    plans=[]
    for args in [('v2_upgrade.py','preflight','--kit',str(kit/'hud-upgrade')),
                 ('horizontal_menu_upgrade.py','preflight','--hud-kit',str(kit/'hud-upgrade'),'--package',str(kit/'menu-upgrade')),
                 ('v2_upgrade.py','activate','--kit',str(kit/'hud-upgrade'),'--menu-package',str(kit/'menu-upgrade')),
                 ('v2_upgrade.py','rollback','--kit',str(kit/'hud-upgrade'),'--menu-package',str(kit/'menu-upgrade'))]:
        c=subprocess.run([sys.executable,str(kit/'hud-upgrade/tools'/args[0]),*args[1:]],cwd=a.output,capture_output=True,text=True,check=True);plans.append(c.stdout)
    report.update(passed=True,interruption_cases=len(report['cases']),packaged_offline_plans=plans,vehicle_connected=False)
    (a.output/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='cases'}))
if __name__=='__main__':main()
