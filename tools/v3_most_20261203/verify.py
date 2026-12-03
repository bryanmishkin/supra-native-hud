"""Native captured-HU MOST contract checks. Offline fixture, not a booted HU.
Run from any directory with the analysis venv; output stays outside Git.
"""
import argparse, json, struct
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC
from native_chb import ROOT, STOP
from runtime_fixture import setup
from provider_fixture import provider_setup
from elf_audit import View


def message(n,p):
 b=n.w(p+0x1c);size=n.w(b+4) if b else 0
 return dict(transmission=n.w(p),variant=n.w(p+4),control=n.w(p+8),destination=int.from_bytes(n.u.mem_read(p+12,2),'little'),source=int.from_bytes(n.u.mem_read(p+14,2),'little'),fblock=n.u.mem_read(p+16,1)[0],instance=n.u.mem_read(p+17,1)[0],function=int.from_bytes(n.u.mem_read(p+18,2),'little'),operation=n.u.mem_read(p+20,1)[0],client_id=n.w(p+24),body=bytes(n.u.mem_read(n.w(b+8),size)).hex() if size else '')


def creation(destination,available,transmission):
 n=provider_setup();client=n.alloc(0x300);n.call(n.symbol('_ZN17CHBMOSTClientImplC1Ev'),[client])
 dev=n.alloc(0x4000);observer=n.alloc(0x20)
 n.call(0xca561c,[dev,0x82,0,observer],[client])
 method=dev+0x54
 assert n.w(method+0x5c)==dev,'Generated constructor must attach the actual method'
 proxy=n.w(client+0x1c)
 # Synthetic discovery/availability fields, not observed Supra registry values.
 n.u.mem_write(dev+0x32,struct.pack('<H',destination));n.u.mem_write(proxy+0x50,bytes([available]))
 if transmission=='factory_create_block':
  wrapper=n.alloc(0x600);n.word(wrapper+0x44,method)
  n.u.reg_write(UC_ARM_REG_R4,wrapper);n.u.reg_write(UC_ARM_REG_SP,STOP+0xff000)
  n.u.emu_start(0x947f5c,0x947f70,count=1000)
  assert n.u.reg_read(UC_ARM_REG_PC)==0x947f70
 elif transmission is not None:n.call(0x100d7ffc,[method,transmission,0])
 owner=n.alloc(0x100);rec=n.alloc(0x100);n.word(owner+4,method)
 n.u.mem_write(rec+0x18,struct.pack('<HBB',123,8,0));n.u.mem_write(rec+0x20,b'\1')
 chars=n.alloc(32);n.u.mem_write(chars,b'V3Native\0');n.call(n.symbol('_ZN9CHBStringC1EPKc'),[rec+0x1c,chars])
 sent=[];events=[];visited=[]
 def observe(n):
  p=n.u.reg_read(UC_ARM_REG_R1);sent.append(message(n,p))
 def event(n):
  p=n.u.reg_read(UC_ARM_REG_R1);events.append(dict(request_id=n.w(p+0x40),message=message(n,p+0x58)))
 n.custom[0x1010c360]=observe;n.custom[0x10125f10]=event
 for a in [0x946c04,0x100d837c]:n.custom[a]=lambda n,a=a:visited.append(hex(a))
 result=n.call(0x946c04,[owner,rec])
 begin=n.w(client+0x174);end=n.w(client+0x178)
 queued=[message(n,p) for p in range(begin,end,32)] if begin else []
 serialized=[]
 for p in range(begin,end,32) if begin else []:
  stream=n.alloc(0x100);n.call(0x11028f00,[stream])
  n.call(0x1012f15c,[stream+4,p])
  data=n.call(0x11028284,[stream]);length=n.w(stream+12)
  serialized.append(dict(writer='native operator<<(IHBOStream&, DSYSMOSTTypes::MessageType const&) @ 0x1012f15c',length=length,hex=bytes(n.u.mem_read(data,length)).hex()))
 if destination==0xffff:
  assert not sent and not events and not queued
 else:
  assert len(sent)==2 and sent[0]['body']=='007b08000156334e617469766500' and sent[1]['body']==''
  assert sent[0]['operation']==6 and sent[1]['operation']==1 and sent[1]['control']==0x100
  assert all(m['fblock']==0x82 and m['function']==0x200 for m in sent)
  assert sent[0]['transmission']==(0 if transmission is None else 4 if transmission=='factory_create_block' else transmission)
  assert len(events)==(2 if available else 0)
  assert len(queued)==(0 if available else 2)
 n.fixture_client=client
 return dict(destination=hex(destination),synthetic_server_available=available,transmission_override=transmission,raw_r0_at_void_handler_return=result,visited=visited,requests=sent,server_events=events,queued=queued,native_serialized_messages=serialized,virtual_target='CHBMOSTClientImpl::requestServerProcessMessage @ 0x1010c360',calls=dict(n.calls)),n


def absent_registry():
 n=provider_setup(False);failure={}
 def fatal(n):
  failure.update(source=n.string(n.u.reg_read(UC_ARM_REG_R1),256).decode(errors='replace'),message=n.string(n.u.reg_read(UC_ARM_REG_R2),700).decode(errors='replace'))
  raise RuntimeError('expected native missing-service failure')
 n.custom[n.resolve('doFatalError')]=fatal
 try:n.call(n.symbol('_ZN17CHBMOSTClientImplC1Ev'),[n.alloc(0x300)])
 except RuntimeError:pass
 assert 'MOSTSubSystem.DSYSMOSTServer' in failure.get('message',''),failure
 return failure


def initializer():
 out=[]
 for ethernet in (0,1):
  for enabled,display in [(0,6),(1,5),(1,6)]:
   n=provider_setup();owner=n.alloc(0x200);comm=n.alloc(0x200);desc=n.alloc(0x100)
   n.word(owner+0xf4,comm);n.word(owner+0x124,desc);n.word(owner+0x10c,display)
   n.u.mem_write(owner+0xe2,bytes([enabled,0,ethernet]));n.word(comm+0x44,2)
   n.call(0x6dde60,[owner])
   out.append(dict(ethernet=ethernet,enabled=enabled,display=display,pending=n.u.mem_read(owner+0xe3,1)[0],communicator_enabled=n.w(comm+0x40)))
   assert n.w(comm+0x40)==int(bool(enabled) and display==6)
 # Execute real resolution-callback instructions through its HUD-init callsite.
 n=provider_setup();owner=n.alloc(0x200);rec=n.alloc(0x100);ordinary=n.alloc(0x200)
 n.u.mem_write(owner+0xe4,b'\1');n.word(owner+0x10c,6);n.word(owner+0xec,ordinary);n.word(ordinary+0x44,2)
 n.word(rec+0x1c,1);observed=[]
 def stop_at_call(n):observed.append(hex(0x6dde60));n.u.emu_stop()
 n.custom[0x6dde60]=stop_at_call
 try:n.call(0x6de214,[owner,rec])
 except AssertionError:pass
 assert observed==['0x6dde60'],('Ethernet caller did not reach HUD initializer',list(n.last))
 view=View(n.images[0]['path']);callers=view.callers(0x6dde60)
 assert callers==[0x6de360,0x6de954,0x6de998],callers
 return dict(gate_cases=out,ethernet_callback_reached=observed,direct_callers=list(map(hex,callers)),boundary='Callback stopped at initializer entry; standalone gate runs use a not-ready communicator. No complete HU boot or successful hardware connection.')


def packetizer_service():
 n=setup('most');owner=n.alloc(0x100);connection=n.alloc(0x40)
 n.call(0x194920,[owner]);n.call(0x1956ac,[connection,0,0x160,0x82],[0,0x200,6,0])
 n.call(0x194bcc,[owner+4,connection])
 assert n.w(owner+0x18)==0
 visited=[]
 for pc in (0x194430,0x19452c,0x19451c):n.custom[pc]=lambda n,pc=pc:visited.append(hex(pc))
 n.call(0x19440c,[owner,0])
 # A non-null boundary object permits native registry lookup, but has no usable
 # virtual methods. If a transport operation is attempted, this case must fail.
 boundary=n.alloc(0x100);n.word(owner+0x18,boundary)
 n.call(0x19440c,[owner,0])
 retained=n.call(0x193f2c,[owner+4,0]);assert n.w(retained+4)==0
 assert '0x19452c' in visited
 # One explicitly synthetic matching registry row, constructed by native code.
 entry=n.alloc(16);n.call(0x153944,[entry,0,0x8200,0x160],[1])
 for offset,value in [(0x20,entry),(0x24,entry+16),(0x28,entry+16)]:n.word(owner+offset,value)
 table=n.alloc(0x100);n.word(boundary,table);trap=n.resolve('fixture_transport_connect_unavailable');n.word(table+0xcc,trap)
 calls=[]
 def unavailable(n):
  sp=n.u.reg_read(UC_ARM_REG_SP)
  calls.append(dict(destination=n.u.reg_read(UC_ARM_REG_R1),fblock=n.u.reg_read(UC_ARM_REG_R2),instance=n.u.reg_read(UC_ARM_REG_R3),function=n.w(sp),operation=n.w(sp+4),return_value=0))
  n.ret(0)
 n.custom[trap]=unavailable;n.call(0x19440c,[owner,0])
 assert calls==[dict(destination=0x160,fblock=0x82,instance=0,function=0x200,operation=6,return_value=0)]
 assert '0x19451c' in visited and n.w(retained+4)==0
 return dict(native_constructor='0x194920',native_connection_constructor='0x1956ac',native_action_dispatch='0x19440c',connection_state=n.w(retained+4),visited=visited,transport_attempts=calls,outcome='No interface returns early. Empty native registry rejects the target. One synthetic matching row reaches the transport-connect boundary; its unavailable return leaves the native connection disconnected.',boundary='Only external transport-connect is substituted, returning unavailable. No success, batch packing or receiver ACK was fabricated.')


def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'outputs/v3-most-native-2026-12-03/native-report.json');a=p.parse_args()
 result=dict(scope='Isolated captured QNX ARM CPU execution, not a booted head unit or receiver',boundaries=['Host allocator; free/delete recorded but memory not reclaimed','Modeled TLS slots, thread, dispatcher, timer-server descriptor, clock, mutex primitives','Logging suppressed; missing function imports and used missing COPY relocations fail','One native registry row reconstructed from retained controller config: MOSTSubSystem.DSYSMOSTServer, component10/instance1, version4.5','Empty observer fixture; logical FBlock82/instance0 and destination0160 are controlled inputs, not vehicle discovery','Experimental transmission4 explicitly set only in named cases; generated default remains0','No physical connection, receiver code change, or vehicle write'])
 result['absent_registry']=absent_registry();result['creation']=[]
 for dest,available,t in [(0xffff,False,None),(0x160,False,None),(0x160,True,None),(0x160,False,4),(0x160,True,4),(0x160,False,'factory_create_block')]:
  case,n=creation(dest,available,t);result['creation'].append(case)
 result['inputs']=[{k:i[k] for k in ('path','sha256','bias')} for i in n.images]
 result['relocations']=dict(n.relocations);result['unresolved_copy_ranges_guarded']=n.unresolved_copies
 result['initializer']=initializer();result['packetizer_service']=packetizer_service()
 result['passed']=True;a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(passed=True,cases=len(result['creation']),report=str(a.out))))
if __name__=='__main__':main()
