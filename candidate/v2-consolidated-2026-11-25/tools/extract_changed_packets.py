#!/usr/bin/env python3
"""Emit private ephemeral packet fixture for monitor-only replay; no network."""
import argparse,collections,hashlib,json,struct,zipfile,ctypes
from pathlib import Path
from differential_guard_replay import library

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('archives',type=Path);p.add_argument('index',type=Path);p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('fixture',type=Path);p.add_argument('report',type=Path);a=p.parse_args()
 old,new=library(a.old),library(a.new);result=[];counts=collections.Counter();buf=bytearray()
 for x in json.loads(a.index.read_text())['files']:
  arc,member=x['copies'][0].split('::',1)
  with zipfile.ZipFile(a.archives/arc) as z:b=z.read(member)
  assert hashlib.sha256(b).hexdigest()==x['sha256'];endian={b'\xd4\xc3\xb2\xa1':'<',b'\xa1\xb2\xc3\xd4':'>'}[b[:4]];pos=24;index=0
  while pos<len(b):
   sec,us,cap,wire=struct.unpack_from(endian+'IIII',b,pos);pos+=16;packet=b[pos:pos+cap];pos+=cap;index+=1
   assert len(packet)==cap==wire
   arr=(ctypes.c_ubyte*cap).from_buffer_copy(packet)
   before,after=old(arr,cap,wire,0x7f000001,65535,0xa030c760),new(arr,cap,wire,0x7f000001,65535,0xa030c760)
   if (before,after)!=(0,2):continue
   off=14;typ=struct.unpack_from('>H',packet,12)[0]
   while typ in (0x8100,0x88a8):typ=struct.unpack_from('>H',packet,off+2)[0];off+=4
   ihl=(packet[off]&15)*4;src,dst=struct.unpack_from('>II',packet,off+12);sp,dp=struct.unpack_from('>HH',packet,off+ihl);cluster=0xa030c760
   assert typ==0x800 and packet[off+9]==6 and (src==cluster or dst==cluster)
   port=dp if dst==cluster else sp;direction='outbound' if dst==cluster else 'inbound';assert port in (30501,30503)
   counts[f'{port}/{direction}']+=1
   buf+=struct.pack('>I',cap)+packet
   result.append({'pcap_sha256':x['sha256'],'packet':index,'packet_sha256':hashlib.sha256(packet).hexdigest(),'bytes':cap,'port':port,'direction':direction})
 assert len(result)==json.loads(a.index.read_text())['summary']['transitions']['ignore->factory']
 a.fixture.write_bytes(buf);a.report.write_text(json.dumps({'packets':len(result),'routes':dict(counts),'fixture_sha256':hashlib.sha256(buf).hexdigest(),'provenance':result,'limitation':'Packet-class change, not warning count or clearance. Fixture remains private; archive contains hashes only.'},indent=2)+'\n');print(dict(counts))
if __name__=='__main__':main()
