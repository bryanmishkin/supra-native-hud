import json, unittest, copy
from audit_pressure_capture import analyze, pressure
from audit_target_elf import resolve_imports

class PressureTests(unittest.TestCase):
    def pair(self):
        return [{'pressure_did':'4205','reply_hex':'6242053200','truncated':False,'requested_ms':100,'received_ms':120}, {'pressure_did':'4201','reply_hex':'6242016400','truncated':False,'requested_ms':120,'received_ms':140}, {'boost_candidate':True,'absolute_kpa':100,'ambient_kpa':100,'absolute_ms':100,'ambient_ms':120}]
    def parse(self,rows):return analyze('\n'.join(map(json.dumps,rows)))
    def test_valid(self):self.assertEqual(self.parse(self.pair())['derived_psi_range'],[0,0])
    def test_incomplete(self):
        with self.assertRaises(ValueError):self.parse(self.pair()[:2])
    def test_reversed(self):
        rows=self.pair();rows[:2]=rows[:2][::-1]
        with self.assertRaises(ValueError):self.parse(rows)
    def test_conversion(self):
        rows=self.pair();rows[2]['absolute_kpa']=101
        with self.assertRaises(ValueError):self.parse(rows)
    def test_timestamp(self):
        rows=self.pair();rows[1]['requested_ms']=119
        with self.assertRaises(ValueError):self.parse(rows)
    def test_latency(self):
        rows=self.pair();rows[1]['received_ms']=201
        with self.assertRaises(ValueError):self.parse(rows)
    def test_bad_reply(self):
        rows=self.pair();rows[0]['reply_hex']='6242013200'
        with self.assertRaises(ValueError):self.parse(rows)
    def test_truncated(self):
        rows=self.pair();rows[0]['truncated']=True
        with self.assertRaises(ValueError):self.parse(rows)
    def test_sentinel(self):
        rows=self.pair();rows[0]['reply_hex']='624205ffff'
        with self.assertRaises(ValueError):self.parse(rows)

class ElfTests(unittest.TestCase):
    def fixtures(self):
        s={'name':'f','version':'V2','weak':False,'default':False}
        c={'imports':[s], 'version_provider':{'V2':['libA.so']}}
        lib={'soname':'libA.so','exports':[dict(s,default=True)]}
        return c,lib
    def test_exact(self):
        c,l=self.fixtures();self.assertEqual(len(resolve_imports(c,[l])[0]),1)
    def test_wrong_version(self):
        c,l=self.fixtures();l['exports'][0]['version']='V1';self.assertEqual(len(resolve_imports(c,[l])[1]),1)
    def test_wrong_provider(self):
        c,l=self.fixtures();l['soname']='libB.so';self.assertEqual(len(resolve_imports(c,[l])[1]),1)
    def test_unversioned_nondefault(self):
        c,l=self.fixtures();c['imports'][0]['version']=None;l['exports'][0]['default']=False;self.assertEqual(len(resolve_imports(c,[l])[1]),1)
    def test_unversioned_default(self):
        c,l=self.fixtures();c['imports'][0]['version']=None;self.assertEqual(len(resolve_imports(c,[l])[0]),1)
    def test_weak_unresolved(self):
        c,l=self.fixtures();c['imports'][0]['weak']=True;self.assertEqual(resolve_imports(c,[]),([],[]))
if __name__=='__main__':unittest.main()
