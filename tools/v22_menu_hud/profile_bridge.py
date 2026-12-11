"""Observe canonical public2.1 file bytes; never infer desired menu state."""
import re
from bridge import Observer

NAME='display-profile-v21'
PREFIX='SUPRA_NATIVE_PROFILE_HEX '

def decode_profile(data):
 match=re.fullmatch(rb'SUPRA-DISPLAY-21\ncolor=([0-9]+)\nslots=([0-9]+(?:,[0-9]+){4})\nwarnings=([0-9]+(?:,[0-9]+){2})\n',data)
 if not match:raise ValueError('Incomplete or noncanonical profile')
 color=int(match[1]);slots=list(map(int,match[2].split(b',')));warnings=list(map(int,match[3].split(b',')))
 if color>12 or any(x>9 for x in slots) or any(x>12 for x in warnings):raise ValueError('Invalid profile choice')
 canonical=('SUPRA-DISPLAY-21\ncolor=%d\nslots=%s\nwarnings=%s\n'%(color,','.join(map(str,slots)),','.join(map(str,warnings)))).encode()
 if canonical!=data:raise ValueError('Noncanonical number')
 return dict(color=color,slots=slots,warnings=warnings)

class ProfileObserver(Observer):
 def __init__(self,root,journal,minimal=False):
  choices={'dashboard-style':tuple('123456789' if minimal else '1234'),'tach-color':tuple('012345'),NAME:()}
  if minimal:choices['minimal-display']=()
  super().__init__(root,journal,choices)
 def line(self,line,offset):
  if line.startswith('SUPRA_NATIVE_MINIMAL_HEX '):
   return self.hex_record(line[len('SUPRA_NATIVE_MINIMAL_HEX '):],'minimal-display',decode_minimal,offset)
  if not line.startswith(PREFIX):return super().line(line,offset)
  return self.hex_record(line[len(PREFIX):],NAME,decode_profile,offset)
 def hex_record(self,value,name,decode,offset):
  if self.pending or self.round is None or name in self.round or name not in self.names:
   self.pending=None;self.round=None;self.rejected+=1;return
  value=value.strip()
  try:
   if value=='absent':data=None
   else:
    if not re.fullmatch('[0-9a-f]{2,382}',value) or len(value)%2:raise ValueError('Invalid hex')
    data=bytes.fromhex(value);decode(data)
  except ValueError:self.round=None;self.rejected+=1;return
  self.add(name,data,offset)


def decode_minimal(data):
 match=re.fullmatch(rb'SUPRA-MINIMAL-1\nbrightness=([0-9]+)\ncolors=([0-9]+),([0-9]+),([0-9]+)\nlimit_mph=([0-9]+)\nhalf_ms=([0-9]+)\npulses=([0-9]+)\n',data)
 if not match:raise ValueError('Incomplete minimal preferences')
 v=list(map(int,match.groups()));brightness,cue,speed,alert,limit,half,pulses=v
 if not(25<=brightness<=100 and brightness%5==0 and all(c<13 for c in (cue,speed,alert)) and 20<=limit<=150 and half in (500,1000) and 1<=pulses<=3):raise ValueError('Invalid minimal preference')
 expected=('SUPRA-MINIMAL-1\nbrightness=%d\ncolors=%d,%d,%d\nlimit_mph=%d\nhalf_ms=%d\npulses=%d\n'%tuple(v)).encode()
 if expected!=data:raise ValueError('Noncanonical minimal preference')
 return dict(brightness=brightness,cueColor=cue,speedColor=speed,alertColor=alert,limitMph=limit,halfMs=half,pulses=pulses)
