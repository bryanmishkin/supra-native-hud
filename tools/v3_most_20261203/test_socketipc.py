"""Offline observer tests; never opens a network interface."""
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from socketipc import Decoder,encode
from capture_coverage import inspect,reassemble
from decode_capture import decode


def pcap(items):
    data=bytearray(struct.pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1))
    for i,(seq,flags,body,reverse) in enumerate(items):
        src=bytes([160,48,199,253] if reverse else [160,48,199,254])
        dst=bytes([160,48,199,254] if reverse else [160,48,199,253])
        tcp=struct.pack('>HHIIBBHHH',5555 if reverse else 40000,40000 if reverse else 5555,seq,0,0x50,flags,65535,0,0)+body
        ip=struct.pack('>BBHHHBBH4s4s',0x45,0,20+len(tcp),i & 0xffff,0,64,6,0,src,dst)+tcp
        packet=bytes(12)+b'\x08\x00'+ip
        data+=struct.pack('<IIII',1700000000+i,0,len(packet),len(packet))+packet
    return bytes(data)


class Tests(unittest.TestCase):
    def parse(self,chunks,**kwargs):
        events=[];d=Decoder(events.append,'fixture','synthetic_control',**kwargs)
        for i,c in enumerate(chunks):d.feed(c,dict(packet=i,monotonic_s=i/10))
        d.finish();return events,d.stats

    def test_every_split_and_coalescing(self):
        a=encode(b'abc',var_tag=2,var_val=19,padding=b'\xe1')
        b=encode(b'xyz',tx_type=4,var_tag=1,var_val=9,padding=b'\xe2')
        for split in range(1,len(a+b)):
            events,stats=self.parse([(a+b)[:split],(a+b)[split:]])
            rows=[x for x in events if x['kind']=='record']
            self.assertEqual([r['raw_hex'] for r in rows],[a.hex(),b.hex()])
            self.assertEqual(stats['decode_errors'],0)
            self.assertEqual(stats['nonzero_padding'],2)
        events,_=self.parse([bytes([x]) for x in a+b])
        self.assertEqual(len([x for x in events if x['kind']=='record']),2)

    def test_field_distinctions(self):
        frames=[encode(tx_type=t,var_tag=g,var_val=v) for t,g,v in [(0,1,0),(1,1,0),(1,2,0),(1,2,7)]]
        events,_=self.parse([b''.join(frames)])
        rows=[x for x in events if x['kind']=='record']
        self.assertEqual([(r['tx_type'],r['var_tag'],r['var_val']) for r in rows],[(0,1,0),(1,1,0),(1,2,0),(1,2,7)])

    def test_malformed_bounds(self):
        for length in [0,1,27,65537,0xffffffff]:
            events,stats=self.parse([struct.pack('<I',length)+encode()])
            self.assertEqual(stats['records'],0);self.assertEqual(stats['decode_errors'],1)
        _,stats=self.parse([encode()+encode()],max_records=1)
        self.assertEqual(stats['records'],1);self.assertEqual(stats['dropped_records'],1)

    def test_all_truncations(self):
        frame=encode(b'x')
        for cut in range(1,len(frame)):
            _,stats=self.parse([frame[:cut]])
            self.assertEqual(stats['records'],0);self.assertEqual(stats['truncated_records'],1)

    def test_payload_bound_and_snapshot_semantics(self):
        body=bytes.fromhex('0160820001708101')
        events,stats=self.parse([encode(body)+encode()+encode(b'x')],max_payload=4)
        self.assertEqual(stats['truncated_payloads'],1)
        self.assertEqual(len([x for x in events if x['kind']=='registry_snapshot']),1)
        self.assertEqual(len([x for x in events if x['kind']=='registry_status_ignored']),2)
        row=next(x for x in events if x['kind']=='record')
        self.assertEqual(bytes.fromhex(row['raw_hex'])[32:40],body)

    def test_reassembly_and_conflicts(self):
        frame=encode(b'x')
        data=pcap([(100,2,b'',False),(111,16,frame[10:],False),(101,16,frame[:10],False),(101,16,frame[:10],False),(101+len(frame),1,b'',False)])
        audit,streams=inspect(data);flow=audit['flows'][0]
        self.assertTrue(flow['decode_eligible']);self.assertEqual(streams[0],frame)
        self.assertEqual(flow['retransmissions_or_overlaps'],1)
        for items in [[(101,16,frame,False)],[(100,2,b'',False),(110,16,frame,False)],
                      [(100,2,b'',False),(101,16,frame,False),(101,16,b'wrong',False)]]:
            a,_=inspect(pcap(items));self.assertFalse(a['flows'][0]['decode_eligible'])

    def test_capture_container_truncation(self):
        a,_=inspect(pcap([(1,2,b'',False)])[:-1]);self.assertIn('truncated_packet_data',a['errors'])

    def test_late_plausible_a01_and_psh_are_not_boundaries(self):
        frame=encode(bytes.fromhex('01608200'))
        # Even genuinely aligned synthetic records at PSH packet boundaries do
        # not independently establish where the original stream began.
        with tempfile.TemporaryDirectory() as td:
            source=Path(td)/'late.pcap'
            source.write_bytes(pcap([(100,24,frame,True),(100+len(frame),24,frame,True)]))
            events=[];audit=decode(source,None,events.append,'synthetic_control')
            self.assertEqual(audit['target_tcp_packets'],2)
            self.assertFalse(audit['flows'][0]['syn_seen'])
            self.assertFalse(any(e['kind'] in ('record','registry_snapshot') for e in events))
            self.assertTrue(any(e['kind']=='stream_not_decoded' for e in events))

    def test_midstream_then_observed_new_connection(self):
        frame=encode(bytes.fromhex('01608200'))
        with tempfile.TemporaryDirectory() as td:
            source=Path(td)/'reconnect.pcap'
            source.write_bytes(pcap([(900,24,frame,True),(100,18,b'',True),(101,16,frame,True)]))
            events=[];audit=decode(source,None,events.append,'synthetic_control')
            self.assertEqual([f['decode_eligible'] for f in audit['flows']],[False,True])
            rows=[e for e in events if e['kind']=='record']
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['provenance'][0]['packet'],3)
            self.assertEqual(rows[0]['provenance'][0]['generation'],1)

    def test_large_feed_provenance(self):
        frame=encode(b'x')
        events,_=self.parse([frame*2000])
        rows=[r for r in events if r['kind']=='record']
        for i,row in enumerate(rows):
            self.assertEqual(row['provenance'][0]['chunk_skip'],i*len(frame))

    def test_loss_and_clock_rejection(self):
        frame=encode(b'x')
        raw=pcap([(100,2,b'',False),(101,16,frame,False)])
        with tempfile.TemporaryDirectory() as td:
            td=Path(td);source=td/'fixture.pcap';side=td/'clock.jsonl';source.write_bytes(raw)
            base=[dict(kind='capture_start',offline=False)]
            from capture_coverage import packets
            for meta,_ in packets(raw):
                base.append(dict(kind='packet',packet=meta['number'],monotonic_s=meta['number'],
                    pcap_sec=meta['timestamp_ns']//10**9,pcap_usec=0,
                    captured=meta['captured'],original=meta['original']))
            base.append(dict(kind='capture_summary',packets=2,pcap_bytes=len(raw),
                kernel_stats_valid=True,kernel_drops=0,interface_drops=0,budget_dropped_packets=0,reason='duration'))
            for field,value in [('kernel_drops',1),('interface_drops',1),('budget_dropped_packets',1),
                                ('kernel_stats_valid',False),('reason','stats_unavailable'),('reason','write_error')]:
                rows=json.loads(json.dumps(base));rows[-1][field]=value
                side.write_text(''.join(json.dumps(r)+'\n' for r in rows))
                events=[];decode(source,side,events.append,'synthetic_control')
                self.assertFalse(any(r['kind']=='record' for r in events),(field,value))
                self.assertTrue(any(r['kind']=='stream_not_decoded' for r in events))
            for rows in [base[:-1],base[:1]+base[2:],base[:2]+[dict(base[2],pcap_sec=0)]+base[3:]]:
                side.write_text(''.join(json.dumps(r)+'\n' for r in rows))
                events=[];decode(source,side,events.append,'synthetic_control')
                self.assertTrue(events[0]['clock_sidecar_errors'])
                self.assertFalse(any(r['kind']=='record' for r in events))
            # Old captures without clocks retain null timestamps; never invent them.
            events=[];decode(source,None,events.append,'synthetic_control')
            row=next(r for r in events if r['kind']=='record')
            self.assertIsNone(row['provenance'][0]['monotonic_s'])

    def test_recorder_offline_roundtrip(self):
        root=Path(__file__).resolve().parents[4]
        binary=Path(os.environ.get('SOCKETIPC_RECORDER',root/'outputs/v3-most-rx-2026-12-03/passive_socketipc-host'))
        self.assertTrue(binary.exists(),'Build the host recorder before testing')
        frame=encode(bytes.fromhex('01608200'),var_tag=2)
        with tempfile.TemporaryDirectory() as td:
            td=Path(td);source=td/'fixture.pcap';prefix=td/'recorded'
            source.write_bytes(pcap([(100,2,b'',False),(200,18,b'',True),(101,16,frame[:3],False),(104,16,frame[3:],False),(201,16,frame,True)]))
            subprocess.run([str(binary),'--offline',str(source),str(prefix)],check=True)
            self.assertEqual(prefix.with_suffix('.pcap').read_bytes(),source.read_bytes())
            self.assertEqual(prefix.with_suffix('.pcap').stat().st_mode & 0o777,0o600)
            self.assertEqual(prefix.with_suffix('.events.jsonl').stat().st_mode & 0o777,0o600)
            events=[];decode(prefix.with_suffix('.pcap'),prefix.with_suffix('.events.jsonl'),events.append,'synthetic_control')
            rows=[x for x in events if x['kind']=='record']
            self.assertEqual(len(rows),2);self.assertNotEqual(rows[0]['direction'],rows[1]['direction'])
            self.assertEqual(rows[0]['raw_hex'],frame.hex());self.assertIsNotNone(rows[0]['provenance'][0]['monotonic_s'])
            # Never overwrite an original or previous recording.
            original={p:p.read_bytes() for p in (source,prefix.with_suffix('.pcap'),prefix.with_suffix('.events.jsonl'))}
            self.assertNotEqual(subprocess.run([str(binary),'--offline',str(source),str(prefix)],capture_output=True).returncode,0)
            self.assertEqual({p:p.read_bytes() for p in original},original)

    def test_recorder_filter_truncation_and_packet_budget(self):
        root=Path(__file__).resolve().parents[4]
        binary=Path(os.environ.get('SOCKETIPC_RECORDER',root/'outputs/v3-most-rx-2026-12-03/passive_socketipc-host'))
        with tempfile.TemporaryDirectory() as td:
            td=Path(td);source=td/'filter.pcap';prefix=td/'filtered'
            data=bytearray(pcap([(1,2,b'',False),(2,16,b'',False)]))
            # Change the second packet's destination port; it must be excluded.
            struct.pack_into('>H',data,24+70+16+14+20+2,5556)
            source.write_bytes(data)
            subprocess.run([str(binary),'--offline',str(source),str(prefix)],check=True)
            rows=[json.loads(x) for x in prefix.with_suffix('.events.jsonl').read_text().splitlines()]
            self.assertEqual(rows[-1]['packets'],1)
            # Original wire length greater than captured length is retained and
            # reported, never silently promoted to loss-free application bytes.
            truncated=bytearray(pcap([(1,2,b'',False)]))
            struct.pack_into('<I',truncated,36,55)
            source=td/'truncated.pcap';source.write_bytes(truncated);prefix=td/'truncated-out'
            subprocess.run([str(binary),'--offline',str(source),str(prefix)],check=True)
            summary=json.loads(prefix.with_suffix('.events.jsonl').read_text().splitlines()[-1])
            self.assertEqual(summary['truncated_packets'],1)
            events=[];decode(prefix.with_suffix('.pcap'),prefix.with_suffix('.events.jsonl'),events.append,'synthetic_control')
            self.assertTrue(any(e['kind']=='stream_not_decoded' for e in events))
            # Exercise the C recorder's actual production packet limit.
            source=td/'limit.pcap';source.write_bytes(pcap([(i,16,b'',False) for i in range(65537)]))
            prefix=td/'limit-out'
            run=subprocess.run([str(binary),'--offline',str(source),str(prefix),'--max-bytes',str(64*1024*1024)],capture_output=True)
            self.assertEqual(run.returncode,3)
            summary=json.loads(prefix.with_suffix('.events.jsonl').read_text().splitlines()[-1])
            self.assertEqual((summary['packets'],summary['budget_dropped_packets'],summary['reason']),(65536,1,'limit'))
            self.assertLessEqual(summary['pcap_bytes'],64*1024*1024)


if __name__=='__main__':unittest.main()
