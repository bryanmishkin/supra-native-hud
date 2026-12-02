"""Isolated emulator SPI stimulus transformer. Not a head-unit or vehicle API.
Only replaces one complete L4C descriptor62 with a captured67-byte payload.
Forwards request/ack exchange ordering; recomputes record CRC8 and frame CRC32.
Unexpected framing or bad original CRC quarantines substitutions until20 valid
frames and2 complete valid CC records restore local synchronization. An error
in a frame already changed is fatal: caller must stop the isolated experiment.
"""
import zlib,time
class Transform:
 def __init__(self,table,payload,after_record=20,after_frame=0,after_seconds=0):
  assert len(table)==256 and len(payload)==67
  self.started=time.monotonic();self.after_seconds=after_seconds
  self.table=table;self.payload=payload;self.after_record=after_record;self.after_frame=after_frame
  self.last_sequence=None;self.skip_frame=False;self.valid_since_error=0;self.valid_cc_since_error=0;self.recoveries=[]
  self.frame=0;self.record=0;self.changed=0;self.disabled=False;self.errors=[];self.events=[]
  self.orig=bytearray();self.out=bytearray();self.seg=bytearray();self.left=0;self.module=0;self.channel=0;self.end=0
  self.header=bytearray();self.body=bytearray();self.need=0;self.ident=0;self.replacing=False;self.changed_frame=False
 def crc8(self,data):
  c=0
  for b in data[:len(data)&255]:c=self.table[c^b]
  return c
 def error(self,reason):
  if self.changed_frame or self.replacing:raise RuntimeError('Framing/CRC failure after transformed bytes: '+reason)
  self.disabled=True;self.errors.append({'frame':self.frame,'reason':reason});self.valid_since_error=0;self.valid_cc_since_error=0
  if reason in ('Original SPI CRC mismatch','Truncated SPI frame') and hasattr(self,'frame_state'):
   for k,v in self.frame_state.items():setattr(self,k,bytearray(v) if isinstance(v,bytearray) else v)
  else:self.header.clear();self.body.clear();self.need=0;self.replacing=False
  self.skip_frame=True
 def l4c(self,b):
  if self.need:
   ix=len(self.body);self.body.append(b);out=self.payload[ix] if self.replacing else b;self.need-=1
   if not self.need:
    if self.crc8(self.body)!=self.header[6]:self.error('L4C payload CRC mismatch');return out
    if self.disabled and self.ident==0x62 and len(self.body)==67:
     self.valid_cc_since_error+=1
     if self.valid_cc_since_error>=2 and self.valid_since_error>=20:
      self.disabled=False;self.recoveries.append({'frame':self.frame,'valid_frames':self.valid_since_error,'valid_cc_records':self.valid_cc_since_error})
    if self.replacing:self.events.append({'frame':self.frame,'record':self.record,'original':bytes(self.body).hex(),'replacement':self.payload.hex()})
    self.header.clear();self.body.clear();self.replacing=False
   return out
  if not self.header:
   if b==0xba:self.header.append(b)
   return b
  if len(self.header)==1 and b!=0xbe:
   self.header=bytearray([b]) if b==0xba else bytearray();return b
  self.header.append(b)
  if len(self.header)==7:
   self.need=int.from_bytes(self.header[2:4],'big')>>2;self.ident=int.from_bytes(self.header[4:6],'big')>>4
   if not 0<self.need<1024:self.error('Invalid L4C length');self.header.clear();self.need=0;return b
   if self.ident==0x62:
    self.record+=1
    if self.need!=67:self.error('Unexpected CC record length')
    if not self.disabled and not self.changed and self.record>=self.after_record and self.frame>=self.after_frame and time.monotonic()-self.started>=self.after_seconds:
     self.replacing=True;self.changed+=1;return self.crc8(self.payload)
  return b
 def chunk(self,raw):
  if len(raw)!=16:
   if self.orig:self.error('Truncated SPI frame');self.orig.clear();self.out.clear()
   return raw
  data=b''.join(raw[i:i+4][::-1] for i in range(0,16,4));start=len(self.orig)
  if not start:self.frame+=1;self.changed_frame=False;self.seg.clear();self.left=0;self.skip_frame=False;self.frame_state={k:(bytearray(getattr(self,k)) if isinstance(getattr(self,k),bytearray) else getattr(self,k)) for k in ('header','body','need','ident','replacing','record')}
  self.orig.extend(data)
  if start==48:
   if zlib.crc32(self.orig[:60])!=int.from_bytes(self.orig[60:64],'big'):self.error('Original SPI CRC mismatch')
   else:self.last_sequence=self.orig[2];self.valid_since_error+=1
  output=bytearray(data)
  for local,b in enumerate(data):
   ix=start+local
   if ix==1:
    self.end=3+int.from_bytes(self.orig[:2],'big')
    if self.end>60:self.error('Invalid SPI payload length');self.end=3
   if ix==2 and b==self.last_sequence and start!=48:self.skip_frame=True
   if 3<=ix<self.end and not self.skip_frame:
    if self.left:
     if self.module==0x14:output[local]=self.l4c(b)
     self.left-=1
    else:
     self.seg.append(b)
     if len(self.seg)==4:
      self.left=int.from_bytes(self.seg[:2],'big');self.module=self.seg[2];self.channel=self.seg[3];self.seg.clear()
      if ix+self.left>=self.end:self.error('Segment crosses frame boundary');self.left=0
   if output[local]!=b:self.changed_frame=True
  self.out.extend(output)
  if start==48:
   if self.changed_frame:self.out[60:64]=zlib.crc32(self.out[:60]).to_bytes(4,'big')
   output=self.out[48:64];self.orig.clear();self.out.clear()
  return b''.join(output[i:i+4][::-1] for i in range(0,16,4))
 def line(self,line):
  if not line.startswith('x '):return line
  raw=bytes.fromhex(line[2:]);out=self.chunk(raw)
  return line if out==raw else 'x '+' '.join(f'{b:02x}' for b in out)+'\n'
 def process_line(self,line):return self.line(line)
 def report(self):return {'scope':__doc__,'frames':self.frame,'cc_records':self.record,'substitutions':self.changed,'disabled':self.disabled,'errors':self.errors,'events':self.events,'recoveries':self.recoveries}

def make_transformer(config):
 from pathlib import Path
 import json,hashlib
 if not config.get('enabled',True) or config.get('passthrough',False):
  class Passthrough:
   def __init__(self):self.lines=0
   def process_line(self,line):self.lines+=1;return line
   def report(self):return {'mode':'exact passthrough','lines':self.lines,'substitutions':0}
  return Passthrough()
 image=Path(config['image']).read_bytes()
 assert hashlib.sha256(image).hexdigest()==config['image_sha256'], 'Image hash mismatch'
 if 'payload_hex' in config:payload=bytes.fromhex(config['payload_hex'])
 else:
  report_bytes=Path(config['capture_report']).read_bytes()
  assert hashlib.sha256(report_bytes).hexdigest()==config['capture_report_sha256'], 'Capture report hash mismatch'
  payload=bytes.fromhex(json.loads(report_bytes)['warning_records'][config.get('capture_record',0)]['wire_payload'])
 assert hashlib.sha256(payload).hexdigest()==config['payload_sha256'], 'Payload hash mismatch'
 return Transform(image[0x48b786-65536:0x48b886-65536],payload,after_record=config.get('after_record',1),after_frame=config.get('after_frame',0),after_seconds=config.get('after_seconds',90))
