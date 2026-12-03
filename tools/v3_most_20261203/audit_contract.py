"""Retain concrete caller/transport evidence and reuse prior Supra observations.
No live observation or receiver invocation. This is not an absence proof.
"""
import hashlib,json,struct,subprocess
from pathlib import Path
from native_chb import ROOT
from provider_fixture import provider_setup
from elf_audit import View

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=ROOT/'outputs/v3-most-native-2026-12-03';out.mkdir(exist_ok=True)
 n=provider_setup();controller=View(n.images[0]['path']);serverpath=ROOT/'outputs/headunit-capture/offline-analysis/most';server=View(serverpath)
 ranges={'controller':[(0x946c04,0x210),(0x947f28,0x380),(0x6dde60,0x190),(0x6de214,0x198),(0x6de7b8,0x220),(0x12c8b4,0x34)],'most':[(0x194920,0x3c),(0x19440c,0x23c),(0x184e50,0xa0),(0x1956ac,0x60)]}
 for name,rs in ranges.items():
  v=controller if name=='controller' else server
  (out/(name+'-native-blocks.txt')).write_text('\n\n'.join('\n'.join(v.dump(a,size)) for a,size in rs)+'\n')
 calls=controller.callers(0x12a2ec)
 assert len(calls)==29
 # Prove PLT relocation resolves to the native setter, rather than assigning a
 # name based on a nearby string or an interior instruction.
 a=0x12a2ec;w1,w2,w3=struct.unpack('<III',controller.read(a,12))
 def imm(w):
  v=w&255;r=((w>>8)&15)*2;return ((v>>r)|(v<<(32-r)))&0xffffffff if r else v
 slot=a+8+imm(w1)+imm(w2)+(w3&4095)
 assert n.w(slot)==n.symbol('_ZN14CHBLogFuncBase15setTransmissionEN13DSYSMOSTTypes17eTransmissionTypeENS0_22eTransmissionTXControlE')
 raw=ROOT/'outputs/most-canvas-live-2026-11-19/most-baseline/observer.stdout'
 observations=[json.loads(line) for line in raw.read_text().splitlines() if line.startswith('{')]
 assert len(observations)==1
 d=observations[0];matches=[[r for r in rows if r['key']>>8 in (0x81,0x82)] for rows in d['snapshots']]
 registry=ROOT/'outputs/v3-factory-named-lifecycle-2026-12-02/native-service-registry.json'
 live=ROOT/'outputs/v3-stock-service-registry-2026-12-02/scene/registry-assessment.json'
 existing=json.loads(registry.read_text());platform=next(x for x in existing['initializer_branches'] if x['platform']==2)
 hmi=ROOT/'work/hmiemu-reference';files=['hmiemu/ports/inic.py','hmiemu/ports/most_net.py','hmiemu/families/g30_high/recipe.py','hmiemu/families/supra_mid/recipe.py','docs/families/mini-digital-guidance.md']
 report=dict(controller_sha256=n.images[0]['sha256'],most_service_sha256=digest(serverpath),transmission_setter=dict(plt=hex(a),resolved_target=hex(n.w(slot)),callers=list(map(hex,calls)),initializer_callers=list(map(hex,controller.callers(0x947f28))),create_block='0x947f5c..0x947f70',scope='Factory block executes type4 on fixture-bound CreateInstance; complete real runtime owner/discovery is not established.'),packetizer=dict(dispatch='0x184ec8..0x184ee8 routes transmission4 to native 0x194c38',owner_constructor='0x18409c constructs handler at parent+0x718',connection_gate='0x19440c requires interface+0x18 and matching native registry',external_connect_slot='interface vtable+0xcc',send_slot='interface vtable+0x28',wire_framing='Not recovered beyond native DSYSMOST message and connection request; no measured batch envelope.'),prior_observation=dict(path=str(raw.relative_to(ROOT)),sha256=digest(raw),snapshots=len(d['snapshots']),rows=[len(x) for x in d['snapshots']],matches81_82=matches,link_state=d.get('link_state'),dropped_snapshots=d.get('dropped_snapshots'),all_headers=d.get('all_headers'),scope='Existing observation only, not a bus-wide or all-lifecycle absence proof.'),receiver_scope=dict(native_registry_source=str(registry.relative_to(ROOT)),native_registry_sha256=digest(registry),initialized_registry_source=str(live.relative_to(ROOT)),initialized_registry_sha256=digest(live),initialized_registry_result=json.loads(live.read_text()),platform2_registered_service_ids=platform['service_ids'],conclusion='No applicable MOST/HUDTerminal receiver parser or external adapter established by these retained registrations. Other IPC/driver paths are not excluded. No invented ingress or receiver rejection test was run.'),hmiemu=dict(commit=subprocess.check_output(['git','-C',str(hmi),'rev-parse','HEAD'],text=True).strip(),files=[dict(path=f,sha256=digest(hmi/f)) for f in files],comparison='INIC mcm() serializes a direct control message and carries no transmission-type argument. Native CHB type4 plus flush cannot be silently mapped to direct calls. MINI documentation calls its 0x300 batch envelope an equivalent experimental inlet, not measured HU packetizer output. Supra recipe inherits G30 ports; lack of MOST port is an emulator boundary only.'))
 report['positive_control']='No runnable MINI 6690 firmware/profile identified in retained inputs. The public implementation is source comparison, not a freshly executed positive control.'
 (out/'contract-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(factory_setter_callers=len(calls),registry_snapshots=len(matches),found_81_82=sum(map(len,matches)),receiver_parser_demonstrated=False)))
if __name__=='__main__':main()
