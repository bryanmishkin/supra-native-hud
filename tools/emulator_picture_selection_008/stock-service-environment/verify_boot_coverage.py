"""Check whether the emulator image omits any original NORboot section."""
import argparse,hashlib,json,struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.workspace.resolve();d=root/'outputs/hud-external-command-2026-11-30/decoded008';baseline=root/'outputs/hud-full-emulator-008/supra-mid';full=(baseline/'full.bin').read_bytes();raw=(baseline/'5ffc.bin').read_bytes();at=raw.index(b'NORboot\0');_,first,end=struct.unpack_from('<3I',raw,at+8);rows=[]
for off in range(at+first,at+end-23,24):
 source,load,packed,size,mem,flags=struct.unpack_from('<6I',raw,off)
 if not source or not size or flags&~4:continue
 file=d/f'5ffc-{load:08x}.bin';code=file.read_bytes();assert len(code)==size,(file,len(code),size)
 image_offset=load-0x40800000;actual=full[image_offset:image_offset+size];assert len(actual)==size
 diff=[i for i,(x,y) in enumerate(zip(code,actual)) if x!=y];padding=full[image_offset+size:image_offset+mem]
 rows.append({'load':hex(load),'source_file':str(file.relative_to(root)),'decoded_bytes':size,'memory_bytes':mem,'source_sha256':hashlib.sha256(code).hexdigest(),'image_sha256':hashlib.sha256(actual).hexdigest(),'changed_byte_offsets':[hex(x) for x in diff],'zero_padding_matches':len(padding)==max(0,mem-size) and not any(padding),'entire_section_present':len(actual)==size})
assert len(rows)==16
assert all(x['zero_padding_matches'] and x['entire_section_present'] for x in rows)
assert all(not x['changed_byte_offsets'] for x in rows if x['load']!='0x40800000')
result={'scope':'Image coverage, not runtime service startup. Original files read only. Existing baseline kernel compatibility changes recorded rather than described as byte-identical stock firmware. No section synthesized or replaced.', 'sections':rows,'section_count':len(rows),'full_sha256':hashlib.sha256(full).hexdigest(),'omitted_sections':0,'runtime_vfs_server_proven':False}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='sections'}));print('Kernel differences:',rows[0]['changed_byte_offsets'])
