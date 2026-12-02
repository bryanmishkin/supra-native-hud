"""Read-only decode of exact008 paired SPI records. Does not send traffic."""
import argparse,json,zlib,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--link',type=Path,required=True);p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
image=a.image.read_bytes();table=image[0x48b786-65536:0x48b886-65536]
assert hashlib.sha256(image).hexdigest()=='4d0206b3fdc55661f40e360b49495e0043bd0838102291219aa393a76427779e','Requires exact receiver008 image'
def crc8(data):
 c=0
 for v in data[:len(data)&255]:c=table[c^v]
 return c
stream=bytearray();origins=[];cur=[];seq=None;packets=[]
for line_no,line in enumerate(a.link.open(),1):
 if not line.startswith('x '):continue
 raw=bytes.fromhex(line[2:])
 if len(raw)!=16:cur=[];continue
 cur.append((line_no,raw))
 if len(cur)!=4:continue
 raw=b''.join(x[1] for x in cur);frame=b''.join(raw[i:i+4][::-1] for i in range(0,64,4));lines=[x[0] for x in cur];cur=[]
 valid=zlib.crc32(frame[:60])==int.from_bytes(frame[60:],'big')
 packet={'index':len(packets),'lines':lines,'crc_valid':valid,'sequence':frame[2],'length':int.from_bytes(frame[:2],'big')};packets.append(packet)
 if not valid or frame[2]==seq or packet['length']>57:continue
 seq=frame[2];off=3;end=off+packet['length']
 while off+4<=end:
  n=int.from_bytes(frame[off:off+2],'big');module=frame[off+2];channel=frame[off+3]
  if not n or off+4+n>end:break
  if module==0x14:
   for ix in range(off+4,off+4+n):stream.append(frame[ix]);origins.append({'packet':packet['index'],'frame_byte':ix,'channel':channel})
  off+=4+n
pos=0;records=[];all_count=0;bad_crc=0
while True:
 pos=stream.find(b'\xba\xbe',pos)
 if pos<0 or pos+7>len(stream):break
 n=int.from_bytes(stream[pos+2:pos+4],'big')>>2;id_=int.from_bytes(stream[pos+4:pos+6],'big')>>4;payload=bytes(stream[pos+7:pos+7+n])
 if len(payload)!=n:break
 valid=crc8(payload)==stream[pos+6];all_count+=1;bad_crc+=not valid
 if id_==0x62:
  records.append({'stream_offset':pos,'length':n,'crc_valid':valid,'header':bytes(stream[pos:pos+7]).hex(),'wire_payload':payload.hex(),'warning_id':int.from_bytes(payload[:2],'big'),'mode':payload[62],'flag':payload[63],'counter':payload[64],'safety_crc':payload[65],'status':payload[66],'origin':origins[pos:pos+7+n]})
 pos+=7+n
report={'scope':__doc__,'source':str(a.link),'source_sha256':hashlib.sha256(a.link.read_bytes()).hexdigest(),'packets':len(packets),'packet_crc_failures':[x for x in packets if not x['crc_valid']],'records_total':all_count,'record_crc_failures':bad_crc,'warning_records':records,'transport':'internal emulated function/graphics SPI, not head-unit admission','outer_crc':'zlib.crc32 first60 decoded bytes; big-endian trailing4; physical wire each4bytes reversed','l4c_crc':'table at48b786, seed0, entire record payload including trailingstatus','limitation':'No frames modified or transmitted; payload safetyCRC/counter admission not yet proven for replay'}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='warning_records'},indent=2));print('warnings',len(records),'ids',sorted({x['warning_id'] for x in records}))
