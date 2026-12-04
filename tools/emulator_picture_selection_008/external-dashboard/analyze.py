"""Independent wire/source/full-display correspondence and cleanup audit."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ric_resource import decode_resource_body
from ric_rle32 import decode_bgra

def audit(run):
 scene=run/'scene';report=json.loads((scene/'external-report.json').read_text())
 rows=json.loads((scene/'external-observations.json').read_text());states=json.loads((scene/'external-states.json').read_text())
 records=report['records'];expected={i:Image.open(scene/f'expected-{i:02d}.png').convert('RGB') for i in range(24)}
 wire=[];first={};latencies=[]
 for r in records:
  b=(scene/f"wire-{r['sequence']:03d}-tx.bin").read_bytes();header=struct.unpack('>HHIHHBBBB',b[:16])
  assert header==(0xb00e,r['method'],len(b)-8,0x5348,r['sequence'],1,1,0,0)
  assert r['method'] in (1,2,3,8),'Unexpected selection or lifecycle command'
  if r['method']!=3:continue
  decoded=decode_resource_body(b[16:]);assert decoded['bitmap']['resolution_pair']==[408,132]
  assert decoded['bitmap']['outer_identity_matches']
  pixels=decode_bgra(b[46:],408*132);image=Image.frombytes('RGBA',(408,132),pixels,'raw','BGRA').convert('RGB')
  index=r['frame'];assert image.tobytes()==expected[index].tobytes()
  assert hashlib.sha256(b[46:]).hexdigest()==r['encoded_sha256']
  wire.append(dict(sequence=r['sequence'],frame=index,resource_id=r['resource_id'],encoded_bytes=len(b[46:])))
  first.setdefault(index,r['completed'])
 baseline={d:Image.open(scene/f'baseline-{d}.png').convert('RGB') for d in ('hud','cluster')}
 actual=[];outside=[]
 for row in rows:
  label=row['label'];hud=Image.open(scene/f'{label}-hud.png').convert('RGB');crop=hud.crop((36,54,444,186))
  matches=[i for i,e in expected.items() if e.tobytes()==crop.tobytes()]
  assert row['frame']==(matches[0] if matches else None)
  if matches:
   i=matches[0];assert row['monotonic']>=first[i]
   masked=hud.copy();masked.paste(baseline['hud'].crop((36,54,444,186)),(36,54))
   outside.append(masked.tobytes()==baseline['hud'].tobytes())
   assert Image.open(scene/f'{label}-cluster.png').convert('RGB').tobytes()==baseline['cluster'].tobytes()
   actual.append(dict(frame=i,label=label,monotonic=row['monotonic']))
 for i in expected:
  first_capture=min(r['monotonic'] for r in actual if r['frame']==i)
  latencies.append((first_capture-first[i])*1000)
 state=[r['state'] for r in states if 'state' in r];mail=[r['mailbox'] for r in states]
 assert all(s['error']==0 for s in state)
 assert all(m['busy']==0 for m in mail)
 final=mail[-1];assert final['decoded']==final['decode_freed']==final['shown']
 assert final['encoded_buffer']==0 and final['buffer_allocations']==final['buffer_frees']
 assert final['valid']==final['length']==0
 assert final.get('cleanup_pending',0)==final.get('remove_pending',0)==0
 assert state[-1].get('cleanup_pending',0)==0
 assert all(report[k] for k in ('passed','owned_resources_released'))
 assert all(report['cleanup_displays_equal_baseline'].values())
 for d in baseline:assert Image.open(scene/f'cleared-{d}.png').convert('RGB').tobytes()==baseline[d].tobytes()
 # Native original pixels and property ownership are checked separately from
 # the complete-screen cleanup comparison and the component's counters.
 last=state[-1];original=last['pixels_original'];original_buffers=[]
 for label in ('started','after-stream','cleared'):
  heap=(scene/f'{label}-heap.bin').read_bytes()
  original_buffers.append(heap[original-0x1000000:original-0x1000000+408*132*4])
 assert all(len(b)==408*132*4 for b in original_buffers) and len(set(original_buffers))==1
 bound=struct.unpack_from('<I',heap,last['property']+0x34-0x1000000)[0]
 assert bound==last['wrapper_original']
 heaps={r['label']:r for r in json.loads((scene/'external-heaps.json').read_text())}
 assert heaps['started']['in_use_bytes']==heaps['after-stream']['in_use_bytes']
 owner=struct.unpack('<I',(scene/'first-upload-owner.bin').read_bytes())[0]
 first_mail=next(r['mailbox'] for r in states if r['label']=='first-upload')
 assert first_mail['app']==owner+0xcf078 and first_mail['owner_vtable']==0x61a32c
 launch=json.loads((scene/'launch-receipt.json').read_text());assert launch['debugger_attached'] is False
 assert not any(s in launch['argv'] for s in ('-gdb','-s','-S'))
 commands=[json.loads(l)['request'] for l in (scene/'qmp-commands.jsonl').read_text().splitlines()]
 assert all(c['execute']=='qmp_capabilities' or (c['execute']=='human-monitor-command' and c['arguments']['command-line'].startswith('pmemsave ')) for c in commands)
 diagnostics=json.loads((scene/'combined-report.json').read_text())['results']
 assert sum(r['request']=='3101a1025c000000' for r in diagnostics)==1
 assert all(r['request'] in ('3101a1025c000000','3102a102') for r in diagnostics)
 assert all(outside)
 originals=json.loads((run/'patch-application.json').read_text())['original_files']
 assert all(hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256'] for r in originals)
 return dict(passed=True,unique_full_crop_matches=len({r['frame'] for r in actual}),matching_captures=len(actual),
  uploads=len(wire),wire=wire,decoded_and_freed=final['decoded'],mailbox_buffers_allocated_and_freed=final['buffer_frees'],
  distinct_resource_ids=sorted({r['resource_id'] for r in wire}),repeated_identical_frame=wire[23]['frame']==wire[24]['frame']==23,
  entire_408x132_correspondence=True,other_hud_pixels_unchanged=True,cluster_unchanged=True,
  cleanup_both_complete_displays_exact=True,no_focus_or_stop_between_updates=True,no_debugger_or_host_writes=True,
  original_pixels_stable_in_snapshots=True,final_original_property_binding_restored=True,
  actual_list_owner_offset='0xcf078',actual_list_vtable='0x61a32c',
  hmi_heap_in_use={k:v['in_use_bytes'] for k,v in heaps.items()},
  all_original_hashes_unchanged=True,source_task_tls=sorted({hex(m['upload_tls']) for m in mail if m['upload_tls']}),
  render_task_tls=sorted({hex(m['tick_tls']) for m in mail if m['tick_tls']}),
  ack_to_first_sample_ms={'min':min(latencies),'max':max(latencies),'median':sorted(latencies)[len(latencies)//2]},
  limits=['Sampled PNG latency includes export and observer delay; not sensor-to-windshield latency.','Modified emulator application including relocated native RIC owner and added adapter; not a stock external binding.','408x132 B00E input exceeds advertised List dimensions; research only.'])

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();r=audit(a.run)
 output=a.output or a.run/'scene/acceptance.json'
 with output.open('x' if a.output else 'w') as f:f.write(json.dumps(r,indent=2)+'\n')
 print(json.dumps({k:v for k,v in r.items() if k!='wire'},indent=2))
