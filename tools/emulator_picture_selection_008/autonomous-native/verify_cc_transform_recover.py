"""Recorded-stream transformation and exact008 native decoder verification only.
Does not prove live SPI admission or a physical deployment interface.
"""
import argparse,json,sys,zlib,struct
from pathlib import Path
from cc_link_transform_recover import Transform
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_asset_package_008 import Native
p=argparse.ArgumentParser();p.add_argument('--capture-report',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=json.loads(a.capture_report.read_text());b=a.image.read_bytes();payload=bytes.fromhex(r['warning_records'][0]['wire_payload']);t=Transform(b[0x48b786-65536:0x48b886-65536],payload,after_record=20)
lines=Path(r['source']).read_text().splitlines(True);out=[t.process_line(l) for l in lines];event=t.events[0];assert t.changed==1 and len(t.events)==1
record=r['warning_records'][19];allowed={};packet_lines={};cur=[];pn=0
for li,line in enumerate(lines,1):
 if not line.startswith('x '):continue
 raw=bytes.fromhex(line[2:])
 if len(raw)!=16:cur=[];continue
 cur.append(li)
 if len(cur)==4:packet_lines[pn]=cur;pn+=1;cur=[]
for origin in record['origin'][6:]:allowed.setdefault(origin['packet'],set()).add(origin['frame_byte'])
for packet in allowed:allowed[packet].update(range(60,64))
changed_bytes=0;changed_frames=[]
for packet,lis in packet_lines.items():
 orig=b''.join(bytes.fromhex(lines[x-1][2:]) for x in lis);new=b''.join(bytes.fromhex(out[x-1][2:]) for x in lis)
 orig=b''.join(orig[k:k+4][::-1] for k in range(0,64,4));new=b''.join(new[k:k+4][::-1] for k in range(0,64,4))
 diffs={i for i in range(64) if orig[i]!=new[i]}
 assert diffs<=allowed.get(packet,set()),(packet,diffs-allowed.get(packet,set()))
 if diffs:
  assert zlib.crc32(new[:60])==int.from_bytes(new[60:],'big');changed_frames.append(packet);changed_bytes+=len(diffs)
for l,o in zip(lines,out):
 if not l.startswith('x '):assert l==o
n=Native(b);n.u.mem_write(0x3001000,payload[:66]);n.call(0x152a3b,0x3002000,0x3001000);actual=bytes(n.u.mem_read(0x3002000,66));expected=b''.join(payload[i:i+2][::-1] for i in range(0,16,2))+payload[16:66];assert actual==expected
# A bad original frame before admission disables substitution and preserves input.
bad=list(lines);first_packet=packet_lines[0];li=first_packet[-1]-1;raw=bytearray.fromhex(bad[li][2:]);raw[-1]^=1;bad[li]='x '+' '.join(f'{v:02x}' for v in raw)+'\n'
failed=Transform(b[0x48b786-65536:0x48b886-65536],payload,after_record=20)
failed_out=[failed.process_line(l) for l in bad];assert failed.changed==1 and failed.recoveries
assert failed.events[0]['frame']>failed.recoveries[0]['frame']
# Corruption during an already emitted replacement aborts the isolated experiment.
fatal=list(lines);target_lines=packet_lines[changed_frames[0]];li=target_lines[-1]-1;raw=bytearray.fromhex(fatal[li][2:]);raw[-1]^=1;fatal[li]='x '+' '.join(f'{v:02x}' for v in raw)+'\n'
ft=Transform(b[0x48b786-65536:0x48b886-65536],payload,after_record=20);aborted=False
try:
 for l in fatal:ft.process_line(l)
except RuntimeError:aborted=True
assert aborted
# Exact duplicate frame does not duplicate local L4C data or trigger edits.
dup=list(lines);lis=packet_lines[r['warning_records'][0]['origin'][0]['packet']];dup[lis[-1]:lis[-1]]=[lines[x-1] for x in lis]
dt=Transform(b[0x48b786-65536:0x48b886-65536],payload,after_record=20);dupout=[dt.process_line(l) for l in dup]
assert dt.record==t.record and dt.events[0]['original']==t.events[0]['original']
assert dupout[lis[-1]:lis[-1]+4]==[lines[x-1] for x in lis]
# Reject a frame mid-CC-record, then feed the exact original retransmission.
warning_packets=sorted({o['packet'] for o in r['warning_records'][0]['origin']});assert len(warning_packets)>=2
middle=warning_packets[len(warning_packets)//2];lis=packet_lines[middle];retry=list(lines)
li=lis[-1]-1;raw=bytearray.fromhex(retry[li][2:]);raw[-1]^=1;retry[li]='x '+' '.join(f'{v:02x}' for v in raw)+'\n'
retry[lis[-1]:lis[-1]]=[lines[x-1] for x in lis]
rt=Transform(b[0x48b786-65536:0x48b886-65536],payload,after_record=20);retryout=[rt.process_line(l) for l in retry]
assert rt.record==t.record and rt.events[0]['original']==t.events[0]['original'] and rt.recoveries
assert retryout[:lis[-1]+4]==retry[:lis[-1]+4]
report={'scope':__doc__,'transform':t.report(),'changed_frames':changed_frames,'changed_bytes':changed_bytes,'untouched_traffic_exact':True,'all_changed_frame_crcs_valid':True,'native_decoder_exact':True,'bad_frame_quarantine_then_validated_recovery':True,'partial_replacement_corruption_aborts':True,'duplicate_frame_mid_record_unchanged_and_deduplicated':True,'rejected_mid_record_frame_rolls_back_and_accepts_retry':True,'decoded_warning_id':int.from_bytes(actual[:2],'little'),'original_malformed_preserved':r['packet_crc_failures']}
a.output.mkdir(parents=True,exist_ok=True);(a.output/'transformed-link.in').write_text(''.join(out));(a.output/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='transform'},indent=2))
