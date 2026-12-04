#!/usr/bin/env python3
"""Bounded native Supra communication inventory; no network or input modification.

Executes original lookup/receive deserializers to the cache-store entry. Then
separately invokes the retained callback to the side-distributor entry and
resolves its existing HMI mapping. Those boundaries are stopped, not treated
as automatic delivery, graphics output or external admission.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *

CODE_SHA='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e'
RAM_SHA='c9563a90f81672415371eacc68d2cc114581ba56ea66d9410e38dbe3967cbc9a'
AUX_SHA='1a317ded67b49d6247e1e6c4802e9c8e7150b0983856a260603490e8699f3aa8'

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():p.error('Output already exists; preserve the prior evidence and choose a new file')
 code=(a.root/'outputs/hud-external-command-2026-11-30/decoded008/5ffc-49800000.bin').read_bytes()
 ram=(a.root/'outputs/hud-initialized-state-2026-12-01/normal-ram.bin').read_bytes()
 assert hashlib.sha256(code).hexdigest()==CODE_SHA and hashlib.sha256(ram).hexdigest()==RAM_SHA
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x10000,(len(code)+4095)&~4095);u.mem_write(0x10000,code)
 u.mem_map(0xc60000,(len(ram)+4095)&~4095);u.mem_write(0xc60000,ram);u.mem_map(0x9000000,0x100000)
 def read(x,n):return bytes(u.mem_read(x,n))
 def word(x):return struct.unpack('<I',read(x,4))[0]
 current=[];publisher=[]
 def hook(uc,pc,size,data):
  if pc==0x142388:
   vals=[uc.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3)]
   current.append(vals);uc.emu_stop()
  if pc==0x15c1a8:
   publisher.append(dict(data=hex(uc.reg_read(UC_ARM_REG_R0)),external_id=uc.reg_read(UC_ARM_REG_R1)));uc.emu_stop()
 u.hook_add(UC_HOOK_CODE,hook)
 def call(pc,*args):
  for reg,val in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):u.reg_write(reg,val)
  u.reg_write(UC_ARM_REG_SP,0x90f0000);u.reg_write(UC_ARM_REG_LR,0x90ffff0|1);current.clear();publisher.clear()
  u.emu_start(pc|1,0x90ffff0,count=200000)
  assert u.reg_read(UC_ARM_REG_PC) in (0x90ffff0,0x142388,0x15c1a8),hex(u.reg_read(UC_ARM_REG_PC))
  return u.reg_read(UC_ARM_REG_R0)
 assert read(0xc7faa0,1)==b'\x01'
 rows=[];md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
 for ix in range(0x1f6):
  d=0x490998+24*ix;vals=struct.unpack('<HHI4I',read(d,24));assert vals[0]==ix and vals[1]==ix and vals[3]==0 and vals[6]==0
  assert call(0x142676,ix)==d
  row=dict(index=ix,descriptor=hex(d),wire_bytes=vals[2],serializer=hex(vals[4]),receiver=hex(vals[5]),flags=vals[3])
  if vals[5]:
   payload=bytes((i*17+3)&255 for i in range(vals[2]))+b'\x01';u.mem_write(0x9001000,payload)
   call(0x1426f0,ix,0x9001000,len(payload));assert len(current)==1
   interface,item,ptr,status=current[0];assert interface<132 and status==1
   base=0x48ba00+8*interface;items,offset,count=struct.unpack('<IHH',read(base,8));assert item<count
   cache=items+16*item;data,callbacks,size,ncb,unused,default=struct.unpack('<IIHBBI',read(cache,16))
   row.update(interface=interface,item=item,cache_owner=hex(base),cache_entry=hex(cache),cache_data=hex(data),native_bytes=size,callback_count=ncb,callbacks=[],default=hex(default),decoded=read(ptr,size).hex())
   for j in range(ncb):
    cb=callbacks+j*12;raw=read(cb,12);fn,mask,z0,kind,predicate,z1=struct.unpack('<IHHBBH',raw)
    detail=dict(record=hex(cb),function=hex(fn),mask=mask,kind=kind,predicate=predicate,raw=raw.hex())
    call(fn)
    detail['publisher']=publisher.copy()
    if publisher:
     external=publisher[0]['external_id'];u.mem_write(0x9002000,b'\xff'*4)
     found=call(0x3fdc66,external,0x9002000)
     detail['hmi_mapping']={'found':found,'signal':hex(word(0x9002000)) if found else None}
    else:detail['no_op']=read(fn&~1,2).hex()=='7047'
    row['callbacks'].append(detail)
   assert read(data,size) is not None
  else:
   u.mem_write(0x9001000,bytes(vals[2]+1));call(0x1426f0,ix,0x9001000,vals[2]+1);assert not current
  rows.append(row)
 for ix in [0x1f6,0xffff]:assert call(0x142676,ix)==0
 # Companion function processor has its own exact bound and matching wire
 # descriptors. No peripheral initialization or emulated ready flags.
 aux=(a.root/'outputs/hud-external-command-2026-11-30/decoded008/5ffb-01000000-flash.bin').read_bytes();assert hashlib.sha256(aux).hexdigest()==AUX_SHA
 au=Uc(UC_ARCH_ARM,UC_MODE_ARM);au.mem_map(0x1000000,(len(aux)+4095)&~4095);au.mem_write(0x1000000,aux);au.mem_map(0x9000000,0x100000)
 def acall(pc,*args):
  for reg,val in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),args):au.reg_write(reg,val)
  au.reg_write(UC_ARM_REG_SP,0x90f0000);au.reg_write(UC_ARM_REG_LR,0x90ffff0|1);au.emu_start(pc|1,0x90ffff0,count=10000)
  assert au.reg_read(UC_ARM_REG_PC)==0x90ffff0
  return au.reg_read(UC_ARM_REG_R0)
 for row in rows:
  ix=row['index'];d=0x113634c+24*ix;assert acall(0x106d5e4,ix)==d
  vals=struct.unpack('<HHI4I',bytes(au.mem_read(d,24)));assert vals[:3]==(ix,ix,row['wire_bytes'])
  row['function_processor_descriptor']=dict(address=hex(d),serializer=hex(vals[4]),receive=hex(vals[5]),flags=vals[3])
 for ix in [0x1f6,0xffff]:assert acall(0x106d5e4,ix)==0
 # Actual retained HMI subscription tables: enumerate ownership, without
 # invoking subscribers or claiming their render effect.
 subscriptions=[]
 for count_at,add,table in [(0x238d138,0,0x238ecd4),(0x238d138,2,0x238db3c),(0x238d140,2,0x238e1d4)]:
  count=struct.unpack('<H',read(count_at+add,2))[0]
  for ix in range(count):
   fn,sig=struct.unpack('<II',read(table+ix*8,8));subscriptions.append(dict(table=hex(table),index=ix,function=hex(fn),signal=sig))
 for row in rows:
  for cb in row.get('callbacks',[]):
   mapping=cb.get('hmi_mapping',{})
   if mapping.get('found'):cb['initialized_subscribers']=[s for s in subscriptions if s['signal']==int(mapping['signal'],16)]
 result=dict(scope=__doc__,code_sha256=CODE_SHA,snapshot_sha256=RAM_SHA,table='0x490998',record_bytes=24,count=502,incoming=sum(bool(x['callbacks'] or x['receiver']!='0x0') for x in rows if 'callbacks' in x),null_receivers=sum(x['receiver']=='0x0' for x in rows),cache_interface_count=132,original_initialized_enable=1,rows=rows,boundaries=['All deserializers execute with one disclosed synthetic payload; stop before 142388 store/notification.','Original snapshot cache data and callback ownership read only; no owner substitution.','Not physical SPI, paired transport, complete callback graph, resource ownership or rendering proof.'])
 result.update(aux_sha256=AUX_SHA,aux_table='0x113634c',aux_lookup='0x106d5e4',callback_publication_count=sum(bool(c['publisher']) for r in rows for c in r.get('callbacks',[])),callback_noop_count=sum(c.get('no_op',False) for r in rows for c in r.get('callbacks',[])),hmi_mapped_count=sum(bool(c.get('hmi_mapping',{}).get('found')) for r in rows for c in r.get('callbacks',[])),subscriber_tables_scope='Read initialized three data-callback tables only; statechart registrations not repeated. Callbacks run separately to 15c1a8, not automatic cache notification.',someip_side_queue=dict(pointer_location='0xe75d04',initialized_value=hex(word(0xe75d04)),enqueue='0x15bdaa',name='msg_queue_someip_items',scope='Static control flow and initialized pointer only; queue send/receive not executed.'))
 with a.output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if __name__=='__main__':main()
