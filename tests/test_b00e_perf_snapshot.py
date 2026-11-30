import struct,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_b00e_perf_snapshot import prepare
from test_b00e_perf_text_trial import TABLE,C70,C71
from b00e_bitmap_trial import focus

def frame(data,reverse=False):
    a,b=b'\xc0\x00\x02\x01',b'\xc0\x00\x02\x02';sp,dp=1000,30502
    if reverse:a,b,sp,dp=b,a,dp,sp
    tcp=struct.pack('>HHIIBBHHH',sp,dp,10,0,0x50,0x18,0,0,0)+data
    ip=struct.pack('>BBHHHBBH4s4s',0x45,0,20+len(tcp),0,0,64,6,0,a,b)+tcp
    return bytes(12)+b'\x08\x00'+ip

def fixture(idle=True,commit=True,omit_reply=None,duplicate=False):
    steps=[(11,TABLE),(9,C70),(9,C71),(9,focus(0xffffffff if idle else 0x66))]
    if commit:steps.append((4,struct.pack('>I',100)))
    req=[];rep=[]
    for i,(method,body) in enumerate(steps,1):
        req.append(struct.pack('>HHIHHBBBB',0xb00e,method,8+len(body),7,i,1,1,0,0)+body)
        if i!=omit_reply:rep.append(struct.pack('>HHIHHBBBB',0xb00e,method,8,7,i,1,1,128,0))
    if duplicate:rep.append(rep[0])
    ps=[frame(b''.join(req)),frame(b''.join(rep),True)]
    return struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1)+b''.join(struct.pack('<IIII',1,0,len(p),len(p))+p for p in ps)
class Tests(unittest.TestCase):
    def test_exact_acknowledged_snapshot_is_only_draft(self):
        r=prepare(fixture());self.assertTrue(r['draft_not_admitted'])
        self.assertEqual(bytes.fromhex(r['restore_model_body_hex']),TABLE)
        self.assertEqual(bytes.fromhex(r['restore_selection70_body_hex']),C70)
        self.assertEqual(bytes.fromhex(r['restore_selection71_body_hex']),C71)
        self.assertNotIn('verified_at_unix',r)
    def test_refuses_active_uncommitted_unanswered_ambiguous(self):
        for kw in [dict(idle=False),dict(commit=False),dict(omit_reply=2),dict(duplicate=True)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):prepare(fixture(**kw))
if __name__=='__main__':unittest.main()
