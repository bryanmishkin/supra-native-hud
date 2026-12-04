"""Build a modified-emulator-only native TestBmp component and bounded patch manifest.

Never modifies input firmware or physical equipment. Adapter code replaces part
of the first built-in test video in an isolated image. Writable state belongs to
the relocated native RIC owner; received pixels are never embedded in this code.
"""
import argparse,hashlib,json,struct,subprocess,sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import SHA
p=argparse.ArgumentParser();p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--divider',type=int,default=6);p.add_argument('--frames',type=int,default=300);p.add_argument('--fault-at',type=int,default=0xffffffff);p.add_argument('--split-original-tick',action='store_true');p.add_argument('--observe-check-control',action='store_true');p.add_argument('--observe-hud-request',action='store_true');p.add_argument('--yield-hud-cc',action='store_true');a=p.parse_args()
if a.yield_hud_cc:a.observe_hud_request=True
if a.observe_check_control and a.observe_hud_request:
 p.error('Select one observer layout; general CheckControl flags cannot replace HUD request observations')
assert 1<=a.divider<=600 and 1<=a.frames<=65536 and 0<=a.fault_at<=0xffffffff
code=a.image.read_bytes();assert hashlib.sha256(code).hexdigest()==SHA
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
base=0xb1e200;end=0xb55718
assert code[base-0x10000:base-0x10000+4]==b'DKIF'
(out/'component.ld').write_text('ENTRY(native_tick)\nSECTIONS { . = 0x%x; .component : { *(.text*) *(.rodata*) *(.data*) *(.bss*) } /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) *(.note*) } }\n'%base)
source=Path(__file__).with_name('component.c').resolve()
(out/'component-source.c').write_bytes(source.read_bytes())
cmd=[sys.executable,'-m','ziglang','cc','-target','arm-freestanding-eabi','-mcpu=cortex_a9','-Oz','-g','-ffreestanding','-fno-builtin','-fno-stack-protector','-fno-unwind-tables','-fno-asynchronous-unwind-tables','-nostdlib','-DFRAME_LIMIT='+str(a.frames),'-DTICK_DIVIDER='+str(a.divider),'-DFAULT_AT_FRAME='+str(a.fault_at)+'u',str(source),'-T',str(out/'component.ld'),'-Wl,-e,native_tick','-Wl,--build-id=none','-o',str(out/'component.elf')]
if a.split_original_tick:cmd.insert(4,'-DSPLIT_ORIGINAL_TICK=1')
if a.observe_check_control:cmd.insert(4,'-DOBSERVE_CHECK_CONTROL=1')
if a.observe_hud_request:cmd.insert(4,'-DOBSERVE_HUD_CC=1')
if a.yield_hud_cc:cmd.insert(4,'-DYIELD_HUD_CC=1')
r=subprocess.run(cmd,capture_output=True,text=True);(out/'compile.stdout').write_text(r.stdout);(out/'compile.stderr').write_text(r.stderr);assert r.returncode==0,r.stderr
with (out/'component.elf').open('rb') as f:
 elf=ELFFile(f);section=elf.get_section_by_name('.component');blob=section.data();assert section['sh_addr']==base
 sym=elf.get_section_by_name('.symtab');symbols={s.name:s['st_value'] for s in sym.iter_symbols() if s.name in ('native_tick','native_control','native_commit','native_remove','native_parent_construct','native_parent_get')}
 undefined=[s.name for s in sym.iter_symbols() if s['st_shndx']=='SHN_UNDEF' and s.name];assert not undefined,undefined
assert base+len(blob)<=end,(len(blob),end-base)
(out/'component.bin').write_bytes(blob)
patches=[]
def patch(address,expected,replacement,why):
 assert code[address-0x10000:address-0x10000+len(expected)]==expected,(hex(address),'mismatch')
 patches.append(dict(address=hex(address),before=expected.hex(),after=replacement.hex(),reason=why))
for address in (0x1de662,0x297de2,0x297f2a):patch(address,bytes.fromhex('3020'),bytes.fromhex('fc20'),'Extend TestBmp object allocation to0xfc for isolated native state')
patch(0x297f56,bytes.fromhex('1021'),bytes.fromhex('dc21'),'Zero initialized extension with original constructor memset')
for address,name,original in ((0x607f8c,'native_tick',0x297fe3),(0x607f94,'native_control',0x297fff)):
 patch(address,struct.pack('<I',original),struct.pack('<I',symbols[name]),'Native '+name+' wrapper; stock entry still called')
def thumb_bl(address,target):
 delta=(target&~1)-(address+4)
 assert delta%2==0 and -(1<<24)<=delta<(1<<24)
 s=(delta>>24)&1;i1=(delta>>23)&1;i2=(delta>>22)&1
 return struct.pack('<HH',0xf000|(s<<10)|((delta>>12)&1023),0xd000|((1^i1^s)<<13)|((1^i2^s)<<11)|((delta>>1)&2047))
for address,original,name in ((0x1a9c2e,0x2b9f89,'native_commit'),(0x1a9ede,0x2ba351,'native_remove'),(0x1a79b6,0x1a75e1,'native_parent_construct')):
 patch(address,thumb_bl(address,original),thumb_bl(address,symbols[name]),'Autonomous accepted-resource lifecycle adapter: '+name)
# Explicit heap relocation of the original RIC owner, not a fabricated owner.
jump=bytearray(thumb_bl(0x1a7a30,symbols['native_parent_get']));jump[3]&=~0x40
patch(0x1a7a30,bytes.fromhex('00487047'),bytes(jump),'Native singleton getter reads constructor-published heap owner')
patch(base,code[base-0x10000:base-0x10000+len(blob)],blob,'Adapter executable code in unused diagnostic-video region; mailbox is native-heap owned, emulator only')
# Large before/after video data belongs in private output, never Git.
manifest=dict(scope='Modified emulated application research, not stock external binding or a car-deployable patch.',source_sha256=SHA,component_sha256=hashlib.sha256(blob).hexdigest(),component_bytes=len(blob),reserved_bytes=end-base,symbols={k:hex(v) for k,v in symbols.items()},frames=a.frames,divider=a.divider,split_original_tick=a.split_original_tick,observe_check_control=a.observe_check_control,observe_hud_request=a.observe_hud_request,yield_hud_cc=a.yield_hud_cc,fault_at=a.fault_at,patches=patches,state=dict(offset=0x30,magic=hex(0x33445548),bytes=204,fields=['magic','version','widget','phase','frames','ticks','cleanup_pending','cleanup_target','property','wrapper_original','wrapper_b','wrapper_c','bitmap_original','bitmap_b','bitmap_c','pixels_original','pixels_b','pixels_c','owner_original','owner_b','owner_c','held_original','held_b','held_c','zero','allocations','frees','owned_bytes','live_gpu_images','private_owners','error','cleanup_count','starts','displayed_frame','gpu_recreates','active','inactive','inactive_usecount','last_return','reentrant','tick_progress','tick_entries','tick_returns','control_entries','last_event','last_data','native_tls','cc_active','cc_alternate','cc_id','cc_queries']),limitations=['Allocation counters track custom wrapper acquisition and release of component ownership, not full guest allocator totals.','owned_bytes counts two custom pixel payloads plus wrappers; excludes native bitmap metadata and pending property-owned GPU resources.','Native original wrapper/bitmap remains untouched and retained alongside the two custom buffers.','Control-callback cleanup shares native graphics context explicitly; runtime verification required.'])
if a.observe_hud_request:manifest['state']['fields'][-4:]=['cc_hud_requested','cc_hud_node','cc_hud_visible','cc_hud_queries']
(out/'patches.json').write_text(json.dumps(manifest,indent=2)+'\n')
manifest['mailbox']={'owner_global':'0x2054718','owner_bytes':0x19dba8,'offset':0x19dba8,'header_bytes':156,'capacity':81920,'stale_ticks':120,
 'fields':['magic','lock','generation','consumed','valid','age','app','id','length','accepted','rejected','busy','removed','decoded','decode_freed','shown','hidden','upload_tls','tick_tls','last_slot','last_width_height','last_kind','remove_tls','last_status','owner_vtable','controller','cleanup_generation','encoded_buffer','buffer_allocations','buffer_frees','remove_pending','remove_requests','remove_batches','cleanup_pending','cleanup_blocked_uploads','warning_resume_pending','warning_resume_generation','warning_resume_previous','warning_resume_count']}
manifest['compile_command']=cmd
manifest['adapter_source_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()
manifest['scheduling']='Every fresh accepted generation is eligible on the next ordinary native tick. State fields track pending cleanup and its target phase; no frame cap or cadence control.'
manifest['persistent_allocation']='Original RIC owner constructed in native-heap storage of 0x19dba8 + 156 bytes; survives display STOP until emulator application exit. No physical deployment qualification.'
(out/'patches.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Avoid huge process environment: caller should apply manifest to isolated full.bin
# at offset VA+0x8ff0000, then launch without HMIEMU_DEV_GPATCH or debugger.
print(json.dumps({k:v for k,v in manifest.items() if k not in ('patches',)},indent=2))
