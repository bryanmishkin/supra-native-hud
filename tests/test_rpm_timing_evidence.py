import unittest
from rpm_refresh_benchmark import crossings_for, stats

class TimingEvidence(unittest.TestCase):
    def test_missing_cue_is_not_dropped_from_denominator(self):
        frames=[dict(at_ms=340,source_ms=340,shift_on=False),dict(at_ms=1040,source_ms=1040,shift_on=True)]
        rows=crossings_for(frames,0,1348)
        self.assertEqual(len(rows),2)
        self.assertTrue(rows[0]['missed'])
        self.assertEqual(rows[1]['latency_ms'],29)

    def test_old_high_frame_does_not_satisfy_new_crossing(self):
        frames=[dict(at_ms=1030,source_ms=600,shift_on=True),dict(at_ms=1100,source_ms=1090,shift_on=True)]
        rows=crossings_for(frames,0,1400)
        self.assertEqual(rows[1]['latency_ms'],89)

    def test_first_flash_off_fails_even_if_on_later(self):
        frames=[dict(at_ms=345,source_ms=340,shift_on=False),dict(at_ms=470,source_ms=465,shift_on=True)]
        row=crossings_for(frames,0,700)[0]
        self.assertFalse(row['first_frame_on']);self.assertFalse(row['missed'])
        self.assertEqual(row['latency_ms'],133)

    def test_partial_final_window_is_not_a_complete_trial(self):
        self.assertEqual(crossings_for([],0,673),[])
        self.assertTrue(crossings_for([],0,674)[0]['missed'])

    def test_small_sample_percentile_does_not_hide_tail(self):
        self.assertEqual(stats(list(range(11))+[90])['p95'],90)

if __name__=='__main__':unittest.main()
