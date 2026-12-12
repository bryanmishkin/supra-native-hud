#!/usr/bin/env python3
"""Prepare a disposable native HMI menu rehearsal; no vehicle operations."""
import argparse,hashlib,json,shutil,subprocess,zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from menu import generate
p=argparse.ArgumentParser();p.add_argument('--retained',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
out=a.output.resolve();out.mkdir(exist_ok=False);old=a.retained.resolve();build=a.build.resolve()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
subprocess.run(['cp','-cR',str(old/'rootfs'),str(out/'rootfs')],check=True)
subprocess.run(['cp','-cR',str(old/'bin'),str(out/'bin')],check=True)
for name in ('launch.py','input.py','capture.py','quit.py'):shutil.copyfile(old/name,out/name)
settings=out/'menu';generate(settings)
base=old/'rootfs/opt/hmi/ID5/data/ro/Plugins/SupraV22Settings'
for name in ('SupraV22Settings.manifest','SupraV22Settings_ALL_Images.zip'):shutil.copyfile(base/name,settings/name)
shutil.copyfile(build/'production/libSupraV22Settings.so',settings/'libSupraV22Settings.so')
texts=json.loads((settings/'texts.json').read_text());content='100000=English\n'+''.join(str(k)+'='+str(v)+'\n' for k,v in sorted(texts.items(),key=lambda x:int(x[0])))
with zipfile.ZipFile(settings/'SupraV22Settings_ALL_Texts.zip','x',zipfile.ZIP_DEFLATED) as z:
 for language in ('en-US','en-UK'):z.writestr(language+'.txt',content)
plugin=out/'rootfs/opt/hmi/ID5/data/ro/Plugins/SupraV22Settings'
before={f.name:sha(f) for f in plugin.iterdir() if f.is_file()}
for name in before:shutil.copyfile(settings/name,plugin/name)
shutil.copyfile(build/'rehearsal/libSupraV22Settings.so',plugin/'libSupraV22Settings.so')
ui=ET.parse(plugin/'SupraV22Settings.xml');events=ui.getroot().find('pluginApp/events');assert events is not None
ET.SubElement(events,'focusEvent',id='53',target='10');ET.indent(ui);ui.write(plugin/'SupraV22Settings.xml',encoding='UTF-8',xml_declaration=True)
profile=json.loads((old/'profile.json').read_text());profile['name']='dual-display-native-menu';profile['purpose']='Actual native cluster controls, focus and persisted preferences; separate factory/context fixtures'
for k,v in profile['paths'].items():
 if isinstance(v,str):profile['paths'][k]=v.replace(str(old),str(out))
(out/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
(out/'preparation.json').write_text(json.dumps(dict(original={k:before[k] for k in before},production={k:sha(settings/k) for k in before},rehearsal={k:sha(plugin/k) for k in before},rehearsal_boundary='Native PluginApp timer observes saved files, requests initial root via framework event53 and requests guest HMI restart after specified saved settings. No direct setting action or focus callback invocation.',original_unchanged=all(sha(base/k)==v for k,v in before.items())),indent=2)+'\n')
print(out)
