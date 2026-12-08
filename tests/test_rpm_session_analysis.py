import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from analyze_rpm_timing_session import analyze
class SessionAnalysis(unittest.TestCase):
    def test_tail_and_partial_evidence_are_explicit(self):
        raw=b''.join((json.dumps(dict(frame_selected=True,sample_ms=100,ack_ms=100+n,source_to_ack_ms=n))+'\n').encode() for n in (5,20,51))+b'{"unfinished"'
        r=analyze(raw);self.assertEqual(r['over_50ms'],1);self.assertTrue(r['incomplete_final_line']);self.assertFalse(r['physical_latency_known'])
    def test_receipt_reuse_is_not_extra_source_update(self):
        raw=b''.join((json.dumps(dict(rpm=1500,sample_ms=t,frame=i))+'\n').encode() for i,t in enumerate((100,100,110,110,120)))
        r=analyze(raw);self.assertEqual(r['consumed_receipt_gaps_ms']['count'],2);self.assertEqual(r['consumed_receipt_gaps_ms']['maximum'],10)
    def test_bad_clock_and_claimed_duration_refused(self):
        for r in [dict(frame_selected=True,sample_ms=100,ack_ms=99),dict(frame_selected=True,sample_ms=100,ack_ms=120,source_to_ack_ms=1)]:
            with self.assertRaises(ValueError):analyze((json.dumps(r)+'\n').encode())
    def test_malformed_complete_line_not_silently_ignored(self):
        self.assertEqual(analyze(b'broken\n')['malformed_complete_lines'],[1])
if __name__=='__main__':unittest.main()
