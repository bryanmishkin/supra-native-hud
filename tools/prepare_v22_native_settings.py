"""Package the audited settings prototype offline. Does not install a plugin."""
import argparse,hashlib,json,shutil,zipfile,struct,zlib
from pathlib import Path
from xml.etree import ElementTree as ET
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--v23',action='store_true')
for name in ('binary','audit','output'):p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args();report=json.loads(a.audit.read_text());sha=hashlib.sha256(a.binary.read_bytes()).hexdigest()
if not report.get('static_gate_passed') or report.get('candidate',{}).get('sha256')!=sha or report.get('vtable_words')!=43:raise ValueError('Missing or stale settings ABI audit')
source=Path(__file__).resolve().parents[1]/('settings/SupraV23Settings' if a.v23 else 'settings/SupraV22Settings')
ui=ET.parse(source/'SupraV22Settings.xml').getroot();manifest=ET.parse(source/'SupraV22Settings.manifest').getroot()
assert [x.attrib for x in ui.findall(".//hmiState[@id='10']/components/checkbox")]==[dict(action='25',id='65',model='36',text='Performance dashboard',textModel='37'),dict(action='29',id='70',model='42',text='Enable shift light',textModel='43'),dict(action='24',id='64',model='34',text='Flash shift light',textModel='35')]
assert ui.find('.//hmiState').get('id')=='10' and ui.find('.//raAction').get('id')=='24'
assert manifest.find('file').text=='{pluginDir}/SupraV22Settings'
entry=ui.find('.//pluginApp')
assert (entry.get('insertStateID'),entry.get('insertAfterFocusID'))==('20','2270'), 'Expected approved Media/Radio placement'
assert ui.find(".//raDataModel[@id='38']").get('modelType')=='Richtext'
assert not ui.findall(".//hmiState[@id='11']/components/button")
assert ui.find(".//gauge[@id='71']").attrib==dict(id='71',model='44',action='31',changeAction='30')
assert ui.find(".//raGaugeModel[@id='44']").attrib==dict(id='44',min='0',max='60',increment='1',value='55')
if a.v23:
 assert len(ui.findall('.//checkbox'))==12
 assert [x.get('action') for x in ui.findall(".//hmiState[@id='12']/components/checkbox")]==['110','111','112']
 assert [x.get('action') for x in ui.findall(".//hmiState[@id='13']/components/checkbox")]==['120','121','122','123','124','125']
a.output.mkdir(parents=True,exist_ok=False)
for f in source.iterdir():shutil.copyfile(f,a.output/f.name)
shutil.copyfile(a.binary,a.output/'libSupraV22Settings.so');shutil.copyfile(a.audit,a.output/'abi-audit.json')
with zipfile.ZipFile(a.output/'SupraV22Settings_ALL_Texts.zip','w',zipfile.ZIP_DEFLATED) as z:
 for language in ('en-US','en-UK'):z.writestr(language+'.txt','100000=English\n1=Performance HUD\n2=Flash shift light\n3=Performance dashboard\n4=Shift light RPM\n5=Turn to set RPM. Saves automatically.\n6=Press to finish. Back returns.\n7=Enable shift light\n'+('8=Dashboard style\n9=Tach color\n10=Wave\n11=Converge\n12=Orbit\n13=Cyan\n14=White\n15=Blue\n16=Green\n17=Amber\n18=Violet\n' if a.v23 else ''))
# The actual native loader rejects an empty ZIP (EOCD only) as a broken image
# database. Keep one valid transparent resource; the text-only UI does not
# reference it. This preserves the declared ImageDBFile contract without
# inventing a visible icon or substituting host-rendered menu pixels.
def png_chunk(kind,data):
 return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
transparent_png=b'\x89PNG\r\n\x1a\n'+png_chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+png_chunk(b'IDAT',zlib.compress(b'\0\0\0\0\0'))+png_chunk(b'IEND',b'')
with zipfile.ZipFile(a.output/'SupraV22Settings_ALL_Images.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.writestr(zipfile.ZipInfo('1.png',(1980,1,1,0,0,0)),transparent_png)
data=dict(schema=1,prototype=True,native_hmi_loaded=False,controller_focus_verified_on_car=False,installed=False,settings_bridge='/var/opt/supra-hud/v1/shift-mode',dashboard_bridge='/var/opt/supra-hud/v1/dashboard-mode',shift_enabled_bridge='/var/opt/supra-hud/v1/shift-light-enabled',shift_rpm_bridge='/var/opt/supra-hud/v1/shift-rpm',shift_rpm=dict(default=6500,minimum=1000,maximum=7000,step=100),worker_opt_in='SUPRA_V2_SHIFT_MODE_FILE',firmware_changed=False,v1_changed=False,entry=dict(factory_state=20,after_focus=2270,native_placement_passed=False),emulator_evidence='Instrumented production actions and application-restart persistence passed at the historical Media/Radio insertion. Owner selected the working Media/Radio entry. Instrumented rotary controls passed save-on-turn, Back/reopen, application restart and bounded rapid turns. See docs/V2-2-NATIVE-RPM-SLIDER-2026-12-07.md.',unverified=['Exact uninstrumented package on target','Physical knob behavior','Installed coding, storage permissions and full-reboot persistence'],deployment='No installation script. Native emulator actions passed; physical installation remains unqualified. Do not install this review package.',sha256={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in a.output.iterdir()})
if a.v23:data.update(candidate_version='2.3',dashboard_styles=['Wave','Converge','Orbit'],tach_colors=['Cyan','White','Blue','Green','Amber','Violet'],style_bridge='/var/opt/supra-hud/v1/dashboard-style',color_bridge='/var/opt/supra-hud/v1/tach-color')
(a.output/'prototype.json').write_text(json.dumps(data,indent=2));print(json.dumps(data))
