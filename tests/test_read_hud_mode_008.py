import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import read_hud_mode_008 as m

class ModeReadTests(unittest.TestCase):
    def test_all_byte_values_and_boundary_meaning(self):
        for value in range(256):
            result=m.decode(bytes.fromhex('62fe23')+bytes([value]))
            self.assertEqual(result['stored_byte_debug_predicate'],0xc2<=value<=0xfe)
            self.assertFalse(result['active_runtime_mode_established'])
            self.assertFalse(result['custom_upload_established'])

    def test_bad_lengths_and_wrong_did_rejected(self):
        for reply in (b'',bytes.fromhex('62fe23'),bytes.fromhex('62fe230001'),bytes.fromhex('62fe2200'),bytes.fromhex('7f22')):
            with self.assertRaises(ValueError):m.decode(reply)

    def test_negative_is_terminal(self):
        self.assertEqual(m.decode(bytes.fromhex('7f2231'))['status'],'negative')

    def test_identity_failure_does_not_send_probe(self):
        sent=[]
        def exchange(req):sent.append(req);return b'wrong receiver'
        with self.assertRaises(ValueError):m.trial(exchange)
        self.assertEqual(sent,[next(iter(m.IDENTITY))])

    def test_only_three_reads_and_no_followup_after_negative(self):
        fixtures={req:b'fixture-'+req for req in m.IDENTITY}
        identity={req:hashlib.sha256(value).hexdigest() for req,value in fixtures.items()}
        for response in (bytes.fromhex('62fe23bf'),bytes.fromhex('7f2233')):
            sent=[]
            def exchange(req):
                sent.append(req)
                return response if req==m.READ else fixtures[req]
            with patch.object(m,'IDENTITY',identity):m.trial(exchange)
            self.assertEqual(sent,[*identity,m.READ])

    def test_arbitrary_requests_rejected_before_socket_creation(self):
        with patch.object(m.socket,'socket',side_effect=AssertionError('must not create socket')):
            for req in (bytes.fromhex('2efe23c2'),bytes.fromhex('3101fe60'),bytes.fromhex('1003'),bytes.fromhex('3101a1025c000000')):
                with self.assertRaises(ValueError):m.exchange('unused','unused',None,req,lambda *a,**k:None)

    def test_default_plan_needs_no_addresses_or_connection(self):
        result=subprocess.run([sys.executable,str(Path(m.__file__))],capture_output=True,text=True,check=True)
        plan=json.loads(result.stdout)
        self.assertFalse(plan['default_network'])
        self.assertEqual(plan['reads'],['22f197','22f101','22fe23'])

if __name__=='__main__':unittest.main()
