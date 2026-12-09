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
 def __init__(self,root,journal):
  super().__init__(root,journal,{'dashboard-style':('1','2','3','4'),'tach-color':tuple('012345'),NAME:()})
 def line(self,line,offset):
  if not line.startswith(PREFIX):return super().line(line,offset)
  if self.pending or self.round is None or NAME in self.round:
   self.pending=None;self.round=None;self.rejected+=1;return
  value=line[len(PREFIX):].strip()
  try:
   if value=='absent':data=None
   else:
    if not re.fullmatch('[0-9a-f]{2,318}',value) or len(value)%2:raise ValueError('Invalid hex')
    data=bytes.fromhex(value);decode_profile(data)
  except ValueError:self.round=None;self.rejected+=1;return
  self.add(NAME,data,offset)
