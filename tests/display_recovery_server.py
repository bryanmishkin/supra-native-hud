"""Explicit loopback RIC peer: delayed replies, never target traffic."""
import socket,struct,time
from v22_integration import V22Server
class DisplayServer(V22Server):
 def __init__(self,case,root):
  super().__init__('gears',root);self.fault_case=case;self.injected=False;self.fault_at=0;self.reply_at=0
 def ric(self,c):
  outer=self
  class Stream:
   def __init__(self):self.pending=b''
   def recv(self,n):return c.recv(n)
   def sendall(self,data):
    self.pending+=data
    while len(self.pending)>=16:
     n=int.from_bytes(self.pending[4:8],'big')+8
     if len(self.pending)<n:return
     packet,self.pending=self.pending[:n],self.pending[n:]
     method=int.from_bytes(packet[2:4],'big')
     eligible=outer.uploads>=5 and method==(3 if outer.fault_case=='display-write' else 2)
     if outer.fault_case=='display-removal':
      previous=outer.requests[-2][0] if len(outer.requests)>1 else None
      eligible=eligible and previous==8 and packet[16:]==b'\0'
     if outer.injected or not eligible:c.sendall(packet);continue
     outer.injected=True;outer.fault_at=time.monotonic()
     split=7 if outer.fault_case=='display-fragment' else 16 if outer.fault_case=='display-body' else 0
     if split:c.sendall(packet[:split])
     if outer.fault_case=='display-factory':outer.trigger.touch()
     time.sleep(.85 if outer.fault_case=='display-lost' else .55)
     if outer.fault_case=='display-bad':packet=packet[:10]+((int.from_bytes(packet[10:12],'big')+1)%65536).to_bytes(2,'big')+packet[12:]
     outer.reply_at=time.monotonic();c.sendall(packet[split:])
  super().ric(Stream())
