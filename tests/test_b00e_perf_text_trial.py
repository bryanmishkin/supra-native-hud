import sys,struct,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from b00e_perf_text_trial import Trial, text_body, snapshots, candidate
from b00e_entertainment import encode,decode

def control(mid,typ,tag,tail):
 p=struct.pack('>IB',mid,typ)+tail
 return struct.pack('>IIBII',100,mid,typ,len(p),tag)+p
TABLE=encode(100,0x66,0x16,[0,0,8,5,8,5],0xffffffff,
 [[[0xffffffff,1],[0x03000001,1],[0x03000002,1],[0x03000003,1],[0xffffffff,1]] for _ in range(8)],[0xffffffff,0xffffffff,0x70,0x71])
C70=control(0x70,0x2c,2,b'\0\0\1');C71=control(0x71,0x13,1,b'\0\1')
class Tests(unittest.TestCase):
 def run_case(self,fail=None,busy=False,cancel=False):
  calls=[];allocated=set();failed=False
  def exchange(p,timeout):
   nonlocal failed
   h=struct.unpack('>HHIHHBBBB',p[:16]);method=h[1];body=p[16:];rid=int.from_bytes(body[4:8],'big');calls.append((method,body))
   if method==3:allocated.add(rid)
   if method==8:allocated.discard(rid)
   if fail and fail(method,body) and not failed:
    failed=True;raise TimeoutError('lost acknowledgment')
   answer=bytes([int(busy or rid in allocated)]) if method==2 else b''
   return struct.pack('>HHIHHBBBB',h[0],method,len(answer)+8,h[3],h[4],1,1,128,0)+answer
  def observe(t,p):
   if cancel:raise KeyboardInterrupt()
  t=Trial(exchange,TABLE,C70,C71,lambda r:None,observe)
  result=t.run();return result,calls,allocated
 def test_restores_all_dependencies_before_deleting(self):
  r,c,a=self.run_case();self.assertTrue(r['protocol_cleanup_ok']);self.assertFalse(a)
  deletion=next(i for i,(m,b) in enumerate(c) if m==8)
  for method,body in [(11,TABLE),(9,C70),(9,C71)]:
   last=max(i for i,x in enumerate(c) if x==(method,body));self.assertLess(last,deletion)
  self.assertFalse(any(m in (1,7) for m,b in c));self.assertFalse(r['visual_pass'])
 def test_busy_pool_never_writes(self):
  r,c,a=self.run_case(busy=True);self.assertTrue(all(m==2 for m,b in c));self.assertFalse(a)
 def test_lost_upload_ack_removes_attempted_resource(self):
  r,c,a=self.run_case(fail=lambda m,b:m==3);self.assertFalse(a);self.assertTrue(r['protocol_cleanup_ok']);self.assertFalse(any(m==11 for m,b in c))
 def test_uncertain_restoration_retains_resources(self):
  r,c,a=self.run_case(fail=lambda m,b:m==11 and b==TABLE)
  self.assertEqual(len(a),6);self.assertFalse(any(m==8 for m,b in c));self.assertFalse(r['protocol_cleanup_ok'])
 def test_lost_graph_ack_still_restores(self):
  r,c,a=self.run_case(fail=lambda m,b:m==11 and b!=TABLE);self.assertFalse(a);self.assertTrue(r['protocol_cleanup_ok'])
 def test_interrupt_cleans(self):
  r,c,a=self.run_case(cancel=True);self.assertFalse(a);self.assertTrue(r['protocol_cleanup_ok'])
 def test_updates_only_rpm_text_between_phases(self):
  r,c,a=self.run_case();writes=[b for m,b in c if m==3]
  self.assertEqual(len(writes),7);self.assertIn('6200'.encode('utf-16-be'),writes[-1]);self.assertEqual(writes[1][4:8],writes[-1][4:8])
 def test_candidate_preserves_shape_states_and_selection_refs(self):
  m=decode(TABLE);n=decode(candidate(m,list(range(0x0300005e,0x03000064))))
  self.assertEqual(m['metadata'],n['metadata']);self.assertEqual(m['trailing_references'],n['trailing_references'])
  for a,b in zip(m['rows'],n['rows']):
   self.assertEqual(a[0],b[0]);self.assertEqual(a[4],b[4]);self.assertEqual([x[1] for x in a],[x[1] for x in b])
 def test_referenced_id_rejected(self):
  with self.assertRaises(ValueError):candidate(decode(TABLE),[0x03000001,*range(0x0300005f,0x03000064)])
 def test_wrong_selection_rejected_before_io(self):
  with self.assertRaises(ValueError):Trial(lambda *x:self.fail('unexpected I/O'),TABLE,C71,C70,lambda r:None,lambda *x:None)
 def test_text_bounds(self):
  for rid,t in [(0x03000064,'RPM'),(0x01000001,'RPM'),(0x03000001,'x'*33),(0x03000001,'\n')]:
   with self.assertRaises(ValueError):text_body(rid,t)
if __name__=='__main__':unittest.main()
