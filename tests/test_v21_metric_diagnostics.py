import json,socket,struct,sys,tempfile,threading,time,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import v21_metric_diagnostics as d

def packet(p,source=0x12,dest=0xf4,kind=1):return struct.pack('>IHBB',len(p)+2,kind,source,dest)+p
class Diagnostics(unittest.TestCase):
 def test_fixed_read_only_requests(self):
  for pid in d.ALLOWED:self.assertEqual(d.request(pid),bytes((1,pid)))
  for pid in (2,0xa4,-1,256,'05',True):
   with self.assertRaises(ValueError):d.request(pid)
 def test_support_continuation(self):
  pages=[bytes.fromhex(x) for x in ('4100be3ea813','4120a007b011','4140fed08411')]
  self.assertTrue(set(d.CANDIDATES)<=d.supported(pages));self.assertNotIn(0x4b,d.supported(pages))
  for wrong in ([pages[1]], [bytes.fromhex('410000000000'),pages[1]], [pages[0],pages[0]]):
   with self.assertRaises(ValueError):d.supported(wrong)
 def test_scaling_and_strictness(self):
  for pid,value,expected in ((4,255,100),(17,0,0),(0x49,128,128*100/255),(0x4a,255,100),(15,70,30)):
   self.assertAlmostEqual(d.decode(pid,bytes((0x41,pid,value)))['value'],expected)
  for reply in (b'\x41\x05',b'\x41\x05\x80\0',b'\x41\x0f\x80',b'\x62\x05\x80'):
   with self.assertRaises(ValueError):d.decode(5,reply)
  self.assertEqual(d.decode(15,b'\x7f\x01\x12')['status'],'negative')
 def exchange(self,reply,fragment=False):
  a,b=socket.socketpair();events=[];errors=[]
  def server():
   try:
    q=d.exact(b,10,time.monotonic()+1);self.assertEqual(q[-2:],b'\x01\x0f')
    if fragment:
     for x in reply:b.sendall(bytes((x,)))
    else:b.sendall(reply)
   except Exception as e:errors.append(e)
   finally:b.close()
  t=threading.Thread(target=server);t.start()
  try:return d.transaction(a,15,time.monotonic()+.25,events),events
  finally:a.close();t.join();self.assertFalse(errors)
 def test_fragmented_coalesced_and_addresses(self):
  reply=packet(b'\x41\x0f\x90',source=0x13)+packet(b'\x7f\x01\x78')+packet(b'\x41\x0f\x46')
  for fragmented in (False,True):
   result,events=self.exchange(reply,fragmented);self.assertEqual(result[0]['value'],30);self.assertEqual(len(events),4)
   self.assertEqual(b''.join(bytes.fromhex(x['wire_hex']) for x in events[1:]),reply)
 def test_bad_lengths_truncated_wrong_reply(self):
  for response in (struct.pack('>IH',1025,1),packet(b'\x41\x0f\x46')[:-1],packet(b'\x41\x11\x46')):
   with self.assertRaises((ValueError,RuntimeError,TimeoutError,ConnectionError)):self.exchange(response)
 def test_plan_is_bounded_and_offline(self):
  plan=d.plan();self.assertTrue(plan['offline']);self.assertEqual(plan['max_total_seconds'],30);self.assertEqual(plan['per_request_deadline_ms'],100)
if __name__=='__main__':unittest.main()
