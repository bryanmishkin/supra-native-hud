import json
from pathlib import Path
import socket
import struct
import subprocess
import sys
import threading
import time
import unittest
from unittest import mock
import tempfile

TOOLS=Path(__file__).resolve().parents[1]/'tools'
sys.path.insert(0,str(TOOLS))
import manual_gear_diagnostics as m

def frame(reply,ecu=0x12,kind=1):
    payload=bytes((ecu,0xf4))+reply
    return struct.pack('>IH',len(payload),kind)+payload

class ManualGearDiagnosticsTests(unittest.TestCase):
    def test_all_bytes_and_transitions(self):
        accepted={3:'N',12:'N',48:'N',129:'1',130:'2',132:'3',136:'4',144:'5',160:'6',192:'R'}
        for raw in range(256):
            r=m.decode(bytes((0x62,0x59,0x40,raw)))
            self.assertFalse(r['validated_vehicle_mapping'])
            self.assertEqual(r['status'] in ('engaged','neutral_gate'),raw in accepted)
            if raw in accepted:self.assertEqual(r['candidate_gear'],accepted[raw])
        for raw in (1,2,4,8,16,32,64):self.assertEqual(m.decode(bytes((0x62,0x59,0x40,raw)))['status'],'synchronizing')
        self.assertEqual(m.decode(bytes.fromhex('6259403f'))['status'],'unlearned')

    def test_lengths_and_prefixes(self):
        for p in ('','62','6259','625940','6259408100','62588181','62415081','7f2231'):
            self.assertNotIn('candidate_gear',m.decode(bytes.fromhex(p)))

    def run_transport(self,segments,did=0x5940,timeout=.5):
        a,b=socket.socketpair();received=[];errors=[]
        def serve():
            try:
                with b:
                    b.settimeout(1);received.append(b.recv(4096))
                    for part in segments:b.sendall(part)
            except BaseException as e:errors.append(repr(e))
        t=threading.Thread(target=serve);t.start();row={}
        try:
            with a:
                try:reply=m.transaction(a,did,time.monotonic()+timeout,row)
                except (OSError,ValueError) as e:reply=e
        finally:t.join(2)
        self.assertFalse(t.is_alive());self.assertFalse(errors)
        self.assertEqual(received,[bytes.fromhex('000000050001f412225940')])
        return reply,row

    def test_fragmented_and_coalesced_records(self):
        good=frame(bytes.fromhex('62594081'))
        for chunks in ([good],[bytes((x,)) for x in good],
                       [frame(bytes.fromhex('225940'),kind=2)+frame(bytes.fromhex('7f2278'))+good],
                       [frame(bytes.fromhex('62594082'),ecu=0x63)+frame(bytes.fromhex('62588102'))+good]):
            reply,row=self.run_transport(chunks)
            self.assertEqual(reply,bytes.fromhex('62594081'))
            self.assertEqual(row['decoded_candidate']['candidate_gear'],'1')
            self.assertEqual(row['frames'][0]['direction'],'tx')
            self.assertTrue(all('monotonic_ns' in r for r in row['frames']))

    def test_negative_and_malformed_record(self):
        reply,row=self.run_transport([frame(bytes.fromhex('7f2231'))])
        self.assertEqual(reply,bytes.fromhex('7f2231'));self.assertEqual(row['status'],'negative')
        for wire in (struct.pack('>IH',1025,1),frame(bytes.fromhex('62594081'))[:-1]):
            reply,row=self.run_transport([wire]);self.assertIsInstance(reply,(OSError,ValueError))

    def test_record_limit(self):
        reply,row=self.run_transport([frame(b'',kind=2)*32])
        self.assertIsInstance(reply,ValueError);self.assertIn('limit',str(reply));self.assertEqual(len(row['frames']),33)

    def test_absolute_deadline(self):
        a,b=socket.socketpair()
        try:
            start=time.monotonic()
            with self.assertRaises(TimeoutError):m.transaction(a,0x5940,start+.02,{})
            self.assertLess(time.monotonic()-start,.3)
        finally:a.close();b.close()

    def test_allowlist_and_offline_default(self):
        for did in (0x5940,0x4150,0x5881,0xf101,0xf197):self.assertEqual(m.request(did)[0],0x22)
        for did in (0x2701,0x1003,0x5f8a,0xf02e,0xd031):
            with self.assertRaises(ValueError):m.request(did)
        r=subprocess.run([sys.executable,str(TOOLS/'manual_gear_diagnostics.py')],check=True,capture_output=True,text=True)
        self.assertEqual(json.loads(r.stdout)['vehicle_support'],'unverified')

    def test_refuses_overwrite_and_hashes_identity_failure(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(m.sys,'platform','darwin'), mock.patch.object(m.socket,'if_nametoindex',return_value=5):
            directory=Path(d)/'evidence';directory.mkdir();(directory/'original').write_bytes(b'keep')
            with mock.patch.object(m.socket,'socket') as factory:
                with self.assertRaises(FileExistsError):m.capture('192.0.2.1','192.0.2.2','test',directory,'N')
                factory.assert_not_called()
            self.assertEqual((directory/'original').read_bytes(),b'keep')
            # Transport is an explicit fake; no interface is opened.
            fake=mock.MagicMock()
            with mock.patch.object(m.socket,'socket',return_value=fake),mock.patch.object(m,'transaction',return_value=b'\x7f\x22\x31') as tx:
                with self.assertRaisesRegex(ValueError,'identity differs'):
                    m.capture('192.0.2.1','192.0.2.2','test',Path(d)/'failed','N')
                self.assertEqual(tx.call_count,1);self.assertEqual(tx.call_args.args[1],0xf101)
            manifest=json.loads((Path(d)/'failed/manifest.json').read_text())
            self.assertFalse(manifest['completed']);self.assertFalse(manifest['mapping_enabled'])

if __name__=='__main__':unittest.main()
