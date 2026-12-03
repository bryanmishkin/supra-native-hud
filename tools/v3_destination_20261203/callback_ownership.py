#!/usr/bin/env python3
"""Persist exact callback ownership and explicitly bounded indirect closures."""
import argparse,hashlib,json,struct
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
from audit_edges import SHA,edges,literals

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve()
 raw=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 b=bytes(65536)+raw;m=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
 graph=json.loads((root/'outputs/v3-destination-producer-2026-12-03/action-publication-audit.json').read_text())
 callbacks={}
 for target,arg,expected in [('0x1aaf48','r0','0x2a5c73'),('0x1ab2f0','r3','0x2a6027'),('0x1b1626','r3','0x1')]:
  rows=[{'action':r['action'],'site':site,'args':v['args']} for r in graph['actions'] for site,v in r['native_boundaries'].items() if v['target']==target]
  assert rows and all(v['args'].get(arg)==expected for v in rows)
  callbacks[target]={'action_count':len({x['action'] for x in rows}),'action_call_site_pairs':len(rows),'fixed_argument':{arg:expected},'sites':sorted({x['site'] for x in rows})}
 assert struct.unpack_from('<I',b,0x520064+0x4c)[0]==0x1b0fc3
 assert struct.unpack_from('<I',b,0x5200b4+0x4c)[0]==0x1b1017
 mode2_edges=edges(raw,{0x1985b8});assert len(mode2_edges)==24
 null_sites=[0x23b570,0x23b594,0x23bbbe,0x24a5ce,0x24d8f2,0x2545d2,0x255f14,0x25982e]
 self_callbacks={0x225c68:0x225c54,0x24a534:0x24a52a,0x24a542:0x24a538,0x24d858:0x24d84e,0x24d866:0x24d85c}
 fixed_callbacks={0x29500e:[0x29450e],0x295044:[0x294522],0x29508a:[0x294536],0x2950d2:[0x29454a],0x29531e:[0x29455e],0x295354:[0x294572],0x295386:[0x294586],0x2953ba:[0x29459a],0x23ecf8:[0x23e568,0x23e57c],0x23ed30:[0x23e590,0x23e5a4]}
 mode2=[]
 for e in mode2_edges:
  site=int(e['site'],16)
  if site in null_sites:c={'kind':'null_callback','targets':[]}
  elif site in self_callbacks:c={'kind':'animation_self_restart','targets':[hex(self_callbacks[site])]}
  elif site in fixed_callbacks:c={'kind':'fixed_native_widget_callbacks','targets':[hex(x) for x in fixed_callbacks[site]],'ownership':'KIListCarousel3D' if site in (0x23ecf8,0x23ed30) else 'SliTsm','limit':'Bounded callback graph recorded in action-publication-audit.json mode2_callback_roots; shared native animation/provider code remains an explicit boundary.'}
  else:
   assert site==0x198568
   c={'kind':'deferred_animation_replay','source':'r3 loaded from stored animation row+8 at198560; row was populated with caller callback at1985ee. No new callback source.'}
  mode2.append({**e,**c})
 ranges=[(0x1aaf48,0x1aaf6e),(0x1aaee2,0x1aaf00),(0x2a5fe0,0x2a6026),(0x2a6026,0x2a6070),(0x1976e4,0x197708),(0x197730,0x197754),(0x1b0fc2,0x1b0fc8),(0x197788,0x197794),(0x1a0a9c,0x1a0aa0),(0x1b1016,0x1b101c),(0x1986a4,0x1986aa),(0x2d2efc,0x2d2f1a),(0x1985b8,0x198644),(0x2a8af6,0x2a8b0e),(0x2a8bec,0x2a8bfe),(0x2a5d5a,0x2a5d66),(0x23e568,0x23e5b8),(0x29450e,0x2945ae),(0x2953c0,0x2953e0)]
 out={'firmware_sha256':SHA,'generated_action_callback_arguments':callbacks,'animation_completion':{'mode1':{'vtable':'0x520064','slot':'0x4c','chain':['0x2d2efc','0x1b0fc2','0x197788','0x1a0a9c','0x2a5e7a'],'meaning':'Load nonzero16-bit chart event from user-data record and enqueue. This mode is fixed for all generated action animation starts.'},'mode2':{'vtable':'0x5200b4','slot':'0x4c','chain':['0x2d2efc','0x1b1016','0x1986a4'],'meaning':'Generic callback-pointer invocation. It has a separate real caller family1985b8 and must not be mislabeled absent or unreachable.'}},'mode2_callers':mode2,'mode2_pointer_literals':literals(raw,{0x1985b8}),'guard_closure':{'table':'0x615110','count':len(graph['guards']),'publication_count':sum(len(x['publication_sites']) for x in graph['guards'].values()),'native_boundaries':{k:v['native_boundaries'] for k,v in graph['guards'].items() if v['native_boundaries']},'unresolved_indirect':{k:v['unresolved_indirect'] for k,v in graph['guards'].items() if v['unresolved_indirect']}},'disassembly':{f'{lo:x}-{hi:x}':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in m.disasm(b[lo:hi],lo)] for lo,hi in ranges},'limits':'Classifies native callback ownership, not external receiver reachability or graphics output. No claim of globally exhaustive indirect control flow. Firmware and initialized source snapshot are unchanged.'}
 ram=(root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
 def read(at,n):return ram[at-0xc60000:at-0xc60000+n] if at>=0xc60000 else b[at:at+n]
 def word(at):return struct.unpack('<I',read(at,4))[0]
 owners=[]
 for table,expected in [(0x23a0e10,'Hmi::Widgets::KIListCarousel3D'),(0x23a49bc,'Hmi::Widgets::SliTsm')]:
  instances=[]
  for index in range(2):
   obj=word(table+4*index);vt=word(obj);typeinfo=word(vt+4);nameptr=word(typeinfo+4);name=read(nameptr,128).split(b'\0')[0].decode();assert name==expected
   instances.append({'index':index,'object':hex(obj),'vtable':hex(vt),'typeinfo':hex(typeinfo),'name':name})
  owners.append({'instance_table':hex(table),'instances':instances,'callback_instance_index':0})
 mode2_pubs={site:v for r in graph['mode2_callback_roots'].values() for site,v in r['publication_sites'].items()}
 mode2_indirect={site:v for r in graph['mode2_callback_roots'].values() for site,v in r['unresolved_indirect'].items()}
 assert mode2_pubs and all(v['signal']=='0x10f' for v in mode2_pubs.values()) and not mode2_indirect
 mode2_boundaries={site:v for r in graph['mode2_callback_roots'].values() for site,v in r['native_boundaries'].items()}
 assert {v['target'] for v in mode2_boundaries.values()}=={'0x198644','0x1985b8','0x39a968','0x2de392','0x1ab36e','0x1ab354','0x1ab2f0'}
 out.update({'snapshot_sha256':hashlib.sha256(ram).hexdigest(),'mode2_widget_ownership':owners,'mode2_callback_graph':{'roots':list(graph['mode2_callback_roots']),'publication_sites':mode2_pubs,'unresolved_indirect':mode2_indirect,'native_boundaries':mode2_boundaries,'nested_timer':'SliTsm2951ca registers fixed294508 for25ticks;294508 calls1aadc0 with0, which publishes signal10F, not1EE.'}})
 assert out['guard_closure']['publication_count']==0 and not out['guard_closure']['unresolved_indirect']
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({'callbacks':callbacks,'mode2_callers':len(mode2),'mode2_classes':{k:sum(r['kind']==k for r in mode2) for k in sorted({r['kind'] for r in mode2})},'guards':out['guard_closure']},indent=2))
if __name__=='__main__':main()
