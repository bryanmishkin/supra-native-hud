"""Native typed path parsing and actual provider slot+dc resolution, offline."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native,SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.image.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA
n=Native(b);provider=0x300d000;n.words(provider+0x1c,0xabf634);n.words(0xd0e368,1);n.words(0xd12a80,0,0x300b000,0,8,0x300c000);n.words(provider+0x98,3,0xd12a80);n.words(provider+0x14c,3,0xd12a80);rows=[]
for text in ['Imports#offline#MaskImage','/Bitmap:Imports#offline#MaskImage','/Theme:Day/ThemeEntryCollection:HUD/ThemeEntry:MaskImage','/Bitmap:16777224']:
 name=0x3009000;obj=0x300a000;n.u.mem_write(name,text.encode()+b'\0');n.call(0x2fa1e0,obj,name);count=int.from_bytes(n.u.mem_read(obj+2,2),'little');components=[]
 for i in range(count):
  kind=n.call(0x2fa2fc,obj,i)[0];ptr=n.call(0x2fa28c,obj,i)[0];components.append({'type':hex(kind),'name':bytes(n.u.mem_read(ptr,100)).split(b'\0')[0].decode()})
 n.call(0x2fa1a0,obj,2);result=n.call(0x2e47a0,provider,name)[0];assert result==name
 rows.append({'input':text,'components':components,'resolved_original_pointer':True})
assert rows[1]['components'][0]['type']=='0x7';assert [r['type'] for r in rows[2]['components']]==['0x1900','0x1921','0x1901']
r={'passed':True,'sha256':SHA,'provider_slot':'0xdc','native_resolver':'0x2e47a0','cases':rows,'scope':'Actual parser, cleanup and provider resolver execute with empty initialized provider. Plain/Bitmap paths return original input. Theme path with no registered theme also returns original input. No theme creation, external admission, package binding or rendering claimed.'};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
