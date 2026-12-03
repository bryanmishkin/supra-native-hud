#!/usr/bin/env python3
"""Trace chart action instructions to native call boundaries, without running guest code.

Includes every action referenced by a validated transition table. Joins both sides
of conditional branches conservatively; calls leaving generated-action regions
are explicit unresolved boundaries, not presumed inaccessible or harmless.
"""
import argparse,collections,hashlib,json,struct,sys
from pathlib import Path
from capstone import *
from capstone.arm import *
from audit_edges import SHA

PUBS={0x191178,0x19117c,0x1911fe,0x1910f0}
REGIONS=((0x1a6600,0x1a7bcc),(0x2a4f00,0x2a9000),
         (0x1aacc4,0x1aadc0),(0x2ccc80,0x2ccdcc),(0x1a5c2c,0x1a5c5e),
         (0x19767c,0x197788),
         (0x225c54,0x225c70),(0x24a52a,0x24a546),(0x24d84e,0x24d86a),
         (0x23e568,0x23e5b8),(0x23ebe6,0x23ed4c),(0x23f9bc,0x23f9cc),
         (0x294508,0x2945ae),(0x294ff2,0x2953e0),(0x2960a0,0x2960b0),
         (0x1aadc0,0x1aadf4),(0x2b318a,0x2b31ec),(0x2b365e,0x2b369e),
         (0x2b3914,0x2b3930),(0x2b3c68,0x2b3c6e),(0x256e18,0x256e2e))
MODE2_ROOTS=[0x225c54,0x24a52a,0x24a538,0x24d84e,0x24d85c,
             0x23e568,0x23e57c,0x23e590,0x23e5a4,
             0x29450e,0x294522,0x294536,0x29454a,0x29455e,0x294572,0x294586,0x29459a,
             0x294508]
VOL=[ARM_REG_R0,ARM_REG_R1,ARM_REG_R2,ARM_REG_R3,ARM_REG_R12,ARM_REG_LR]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve()
 sys.path.insert(0,str(root/'work/hmiemu-reference'));from hmiemu.families.g30_high import statechart
 raw=(root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
 b=bytes(65536)+raw;statechart.SWITCH_KI=b'Logic_NaviParentHUD.r.L.r1.NaviParentHUD_Off';chart=statechart.Chart(b);trans=list(chart.transitions());ids=sorted({x for t in trans for x in t['act']});entries={x:struct.unpack_from('<I',b,0x615314+x*4)[0]&~1 for x in range(max(ids)+1)}
 assert len(entries)==1468 and all(e==0 or 0x1a6600<=e<0x2a9000 for e in entries.values())
 assert {i for i,e in entries.items() if e}==set(ids)
 assert struct.unpack_from('<I',b,0x615314+len(entries)*4)[0]==0x39310c
 guard_ids=sorted({v for t in trans for v in t['grd']})
 assert guard_ids==list(range(129))
 assert struct.unpack_from('<I',b,0x2a8de4)[0]==0x615110
 guards={v:struct.unpack_from('<I',b,0x615110+v*4)[0]&~1 for v in guard_ids}
 switch_offsets=struct.unpack_from('<5H',b,0x2a8b10)
 assert switch_offsets==(6,51,216,255,274)
 switch_targets=[0x2a8b0e+2*x for x in switch_offsets]
 md=Cs(CS_ARCH_ARM,CS_MODE_THUMB);md.detail=True;cache={};allrows=[]
 def ins(pc):
  if pc not in cache:cache[pc]=next(md.disasm(b[pc:pc+4],pc,count=1),None)
  return cache[pc]
 def inrange(pc):return any(lo<=pc<hi for lo,hi in REGIONS)
 def walk(entry):
  work=collections.deque([entry]);states={entry:{}};bounds={};unresolved={};pubs={};steps=0
  def put(pc,s):
   if not inrange(pc):return
   old=states.get(pc);new=s.copy() if old is None else {r:v for r,v in old.items() if s.get(r)==v}
   if old is None or new!=old:states[pc]=new;work.append(pc)
  while work:
   pc=work.popleft();steps+=1
   if steps>50000:raise RuntimeError('Exceeded action CFG budget')
   i=ins(pc);before=states[pc];after=before.copy()
   if i is None:unresolved[pc]={'kind':'undecoded'};continue
   ops=i.operands;writes=i.regs_access()[1]
   for r in writes:after.pop(r,None)
   def val(o):return o.imm if o.type==ARM_OP_IMM else before.get(o.reg) if o.type==ARM_OP_REG else None
   value=None
   if len(ops)>=2 and ops[0].type==ARM_OP_REG:
    if i.mnemonic in ('mov','movs','mov.w','movw'):value=val(ops[1])
    elif i.mnemonic.startswith(('add','sub')) and len(ops) in (2,3):
     x=val(ops[1]) if len(ops)==3 else before.get(ops[0].reg);y=val(ops[-1])
     if x is not None and y is not None:value=(x-y if i.mnemonic.startswith('sub') else x+y)&0xffffffff
    elif i.mnemonic in ('ldr','ldr.w') and ops[1].type==ARM_OP_MEM and ops[1].mem.base==ARM_REG_PC:
     pos=((pc+4)&~3)+ops[1].mem.disp
     if 0<=pos<len(b)-4:value=struct.unpack_from('<I',b,pos)[0]
    if value is not None and i.cc in (ARM_CC_AL,ARM_CC_INVALID):after[ops[0].reg]=value
   direct=next((o.imm&~1 for o in ops if o.type==ARM_OP_IMM),None)
   iscall=i.group(CS_GRP_CALL)
   isbranch=i.group(CS_GRP_JUMP)
   if pc==0x2a8b0a:
    assert i.mnemonic=='tbh'
    for target in switch_targets:put(target,after)
    continue
   if iscall or isbranch:
    # BX LR is the ordinary function return; other indirect edges remain explicit.
    if direct is None:
     if i.mnemonic=='bx' and ops[0].reg==ARM_REG_LR:continue
     if pc==0x2a5d64:
      unresolved[pc]={'kind':'resolved_action_table','instruction':i.mnemonic+' '+i.op_str,'table':'0x615314','root_count':len(ids),'coverage':'All referenced nonnull entries independently traced in actions.'}
     elif pc==0x2a8bfc:
      unresolved[pc]={'kind':'resolved_guard_table','instruction':i.mnemonic+' '+i.op_str,'table':'0x615110','root_count':len(guards),'coverage':'All guard entries independently traced in guards.'}
     else:unresolved[pc]={'kind':'indirect','instruction':i.mnemonic+' '+i.op_str}
    elif direct in PUBS:
     pubs[pc]={'target':hex(direct),'signal':hex(before[ARM_REG_R1]) if ARM_REG_R1 in before else None,'r0':hex(before[ARM_REG_R0]) if ARM_REG_R0 in before else None}
    elif inrange(direct):put(direct,before if iscall else after)
    else:
     bounds[pc]={'target':hex(direct),'instruction':i.mnemonic+' '+i.op_str,'args':{md.reg_name(r):hex(v) for r,v in before.items() if r in (ARM_REG_R0,ARM_REG_R1,ARM_REG_R2,ARM_REG_R3)}}
    if iscall:
     for r in VOL:after.pop(r,None)
     put(pc+i.size,after)
    elif i.cc not in (ARM_CC_AL,ARM_CC_INVALID) or i.mnemonic in ('cbz','cbnz'):
     put(pc+i.size,after)
   elif ARM_REG_PC not in writes:put(pc+i.size,after)
  return {'entry':hex(entry),'steps':steps,'publication_sites':{hex(k):v for k,v in pubs.items()},'native_boundaries':{hex(k):v for k,v in bounds.items()},'unresolved_indirect':{hex(k):v for k,v in unresolved.items()}}
 for ident,entry in entries.items():
  if not entry:continue
  row=walk(entry);row['action']=hex(ident);row['referenced_by_transition']=ident in ids;allrows.append(row)
 special=[t for t in trans if 0x2bb in t['act']]
 out={'sha256':SHA,'transition_count':len(trans),'referenced_action_count':len(ids),'action_regions':[[hex(x) for x in r] for r in REGIONS],
  'action_table_slots':len(entries),'state_engine_switch':{'site':'0x2a8b0a','table':'0x2a8b10','index_bound':4,'targets':[hex(x) for x in switch_targets]},'guards':{hex(v):walk(entry) for v,entry in guards.items()},'mode2_callback_roots':{hex(e):walk(e) for e in MODE2_ROOTS},'callback_roots':{hex(e):walk(e) for e in [0x2a5c72,0x2a6026]},'actions':allrows,'literal_1ee_action':{'action':'0x2bb','entry':'0x2a722e','transitions':[{'id':t['k'],'required':[chart.names_states[s] for s in t['req']],'target':[chart.names_states[s] for s in t['tgt']]} for t in special]},
  'limits':'Read-only conservative intraregion graph. Native call boundaries and indirect transfers outside generated-action regions are not executed and remain explicit. Register constants at a site are local candidates after conservative joins. No assertion that all indirect or data-driven producers have been exhausted.'}
 a.output.write_text(json.dumps(out,indent=2)+'\n')
 pubs={(site,v['target'],v['signal']) for r in allrows for site,v in r['publication_sites'].items()};bounds={site:val for r in allrows for site,val in r['native_boundaries'].items()};ind={site:val for r in allrows for site,val in r['unresolved_indirect'].items()}
 print(json.dumps({'transitions':len(trans),'referenced_actions':len(ids),'table_slots':len(entries),'publications':sorted(pubs),'boundaries':len(bounds),'indirect':ind},indent=2))
if __name__=='__main__':main()
