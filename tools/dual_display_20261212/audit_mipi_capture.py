#!/usr/bin/env python3
"""Audit native MIPI source-control evidence and unchanged receiver cleanup.

Reads retained inputs and completed emulator traces only. Native excerpts stay
in the private output; no firmware, guest state or physical device is modified.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','evidence','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();assert not a.output.exists();a.output.mkdir();root=a.workspace;e=a.evidence
fp=root/'outputs/hud-full-emulator-008/supra-mid/k_image.bin';data=fp.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(data)=='e319c4f78caed328d040f6ea47ed4b9294f8a8be9d31b938954aa80bffb66ce5'
def read(address,n):return data[address-0x1000000:address-0x1000000+n]
strings={0x107f300:b'Received GSS notification to turn the capturing on',0x107f72c:b'Received GSS notification to turn the capturing off'}
for address,b in strings.items():assert read(address,len(b))==b
packets=[]
for address in range(0x113a29c,0x113a2dc,8):
 raw=read(address,8);packets.append(dict(address=hex(address),hex=raw.hex(),command=raw[0],register=int.from_bytes(raw[1:4],'little'),value=int.from_bytes(raw[4:8],'little')))
assert [(x['register'],x['value']) for x in packets if x['command']==0x12]==[(0x4d008,0x81),(0x4d008,0x80),(0x48108,0x13),(0x4d008,0x60000),(0x4d008,0),(0x48108,0x80)]
cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB);callers=[]
for start,end,packet in ((0x107f0c0,0x107f0d6,0x113a2a4),(0x107f112,0x107f126,0x113a29c),(0x107f40c,0x107f422,0x113a2d4),(0x107f4b4,0x107f4c6,0x113a2c4),(0x107f4dc,0x107f4f0,0x113a2bc)):
 ins=list(cs.disasm(read(start,end-start),start));assert any(i.mnemonic=='bl' and i.op_str=='#0x105b0b8' for i in ins)
 callers.append(dict(start=hex(start),packet=hex(packet),instructions=[dict(address=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
(a.output/'native-source.json').write_text(json.dumps(dict(input=str(fp),sha256=sha(data),strings={hex(k):v.decode() for k,v in strings.items()},packets=packets,callers=callers),indent=2)+'\n')
run=e/'capture-mipi-gated-01';rows=[json.loads(x) for x in (run/'plugin-events.jsonl').read_text().splitlines()]
selected=[r for r in rows if r['kind'] in ('capture-start-return','stop-reset-return','stop-drain-return','capture-stop-return')]
assert [r['kind'] for r in selected]==['capture-start-return','stop-reset-return','stop-drain-return','capture-stop-return']*3
for i in range(0,len(selected),4):
 start,clear,drain,stop=selected[i:i+4]
 assert [r['r'][0] for r in (start,clear,drain,stop)]==[0,0,209,0]
 assert clear['activity_words'][7]&255==76 and stop['activity_words'][7]&255==76 and stop['pool'][44]==0
 between=[r for r in rows if clear['host_ns']<r.get('host_ns',0)<stop['host_ns']]
 assert not any(r['kind']=='kernel-async-enter' for r in between),'Rearm during shutdown'
gdc=[json.loads(x) for x in (run/'gdc.jsonl').read_text().splitlines()]
gate=[r for r in gdc if r.get('address')==0x4d008]
assert [r['value'] for r in gate]==[0x80,0x81,0,0x60000]*3
observed=[r['r'][0] for r in rows if r['kind']=='factory-capture-control'];assert observed==[16,17]*3
frames=json.loads((e/'capture-mipi-worker-01/native-title-verification.json').read_text());assert frames['passed']
closed=json.loads((run/'result.json').read_text());assert closed['original_image_unchanged'] and not closed['errors']
report=dict(passed=True,scope=__doc__,receiver_application_unchanged=True,cycles=3,
 source_control='Original FP SPI writes from native MIPI init/stop; emulator bridges output state into CSI0 only.',
 native_results=[dict(kind=r['kind'],result=r['r'][0],activity_state=r['activity_words'][7]&255,port_state=r['pool'][44]) for r in selected],
 controls=observed,register_values=[r['value'] for r in gate],native_titles_and_exact_restoration=True,
 limitations=['Models the missing upstream source-on/off connection, not a complete display-chip specification.',
 'No physical register semantics or electrical stop timing qualified; native SPI sequence is retained evidence.',
 'No claim that an already orphaned native activity is recoverable; this prevents modeled frame events after the native source stops.',
 'Raw drain return209 is retained; it is not relabeled a zero return or bypassed.',
 'Observed native run uses read-only GDB/plugin; unobserved supervisor acceptance is separate.'],
 identities={str(f.relative_to(e)):sha(f.read_bytes()) for f in (run/'plugin-events.jsonl',run/'gdc.jsonl',run/'result.json',e/'capture-mipi-worker-01/native-title-verification.json')})
(a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,cycles=3)))
