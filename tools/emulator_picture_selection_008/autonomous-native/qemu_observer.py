#!/usr/bin/env python3
"""Pass-through QEMU launcher adding read-only-observation QMP to the lab GP.

QMP is used only by the paired runner for physical memory snapshots. It does
not supply frame pixels, set registers, invoke guest routines, or pause CPUs.
"""
import json,os,sys,subprocess,stat,hashlib
from pathlib import Path
actual=os.environ['AUTONATIVE_QEMU_REAL'];args=sys.argv[1:]
if '-M' in args and args[args.index('-M')+1]=='minidig':
 if os.environ.get('AUTONATIVE_LINK_PROXY_CONFIG'):
  original=Path(os.environ['MINIDIG_LINK']).resolve();proxy=original.with_name('link-proxy')
  assert not Path(str(proxy)+'.in').exists(),'Proxy destination must be fresh'
  Path(str(proxy)+'.in').touch()
  for suffix in ('.kw','.gw'):
   path=Path(str(original)+suffix)
   if not path.exists():os.mkfifo(path)
   assert stat.S_ISFIFO(path.stat().st_mode)
  os.mkfifo(str(proxy)+'.kw')
  for suffix in ('.out','.gw'):Path(str(proxy)+suffix).symlink_to(str(original)+suffix)
  log=Path(str(proxy)+'.stderr').open('wb')
  configuration=Path(os.environ['AUTONATIVE_LINK_PROXY_CONFIG']).read_bytes()
  config=json.loads(configuration)
  saved={}
  for name,path in (('proxy',Path(__file__).with_name('link_proxy.py')),('transform',Path(config['module']))):
   data=path.read_bytes();Path(str(proxy)+'.'+name+'-source.py').write_bytes(data);saved[name]=hashlib.sha256(data).hexdigest()
  Path(str(proxy)+'.config.json').write_bytes(configuration)
  child=subprocess.Popen([sys.executable,str(Path(__file__).with_name('link_proxy.py')),'--original',str(original),'--proxy',str(proxy),'--parent',str(os.getpid()),'--config',os.environ['AUTONATIVE_LINK_PROXY_CONFIG']],stdout=log,stderr=log)
  log.close()
  Path(str(proxy)+'.launch.json').write_text(json.dumps(dict(pid=child.pid,parent=os.getpid(),original=str(original),proxy=str(proxy),config=os.environ['AUTONATIVE_LINK_PROXY_CONFIG'],source_sha256=saved,config_sha256=hashlib.sha256(configuration).hexdigest(),scope='Emulator peripheral input only; output and GP-to-KSS wake remain shared unchanged'),indent=2))
  os.environ['MINIDIG_LINK']=str(proxy)
 args+=['-qmp','unix:'+os.environ['AUTONATIVE_QMP']+',server=on,wait=off']
 assert not any(x in args for x in ('-gdb','-S','-s'))
 Path(os.environ['AUTONATIVE_LAUNCH_RECEIPT']).write_text(json.dumps({'argv':[actual]+args,'debugger_attached':False,'qmp_scope':'Observation only; runner records all commands'},indent=2))
os.execv(actual,[actual]+args)
