import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('v2_frame',Path(__file__).resolve().parents[1]/'tools/emulator_picture_selection_008/v2-popup/v2_frame.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class FrameTests(unittest.TestCase):
    def test_stale_or_invalid_sample_clears_rpm_and_shift(self):
        for rpm,age in ((6500,.51),(6500,-1),(None,0),(-1,0),(9001,0),(float('nan'),0),(float('inf'),0),(6500,float('nan'))):
            self.assertEqual(m.frame_text(rpm,age),['PERF V2','RPM --','BOOST -- PSI'])
    def test_shift_threshold_and_simulation_disclosure(self):
        self.assertEqual(m.frame_text(6499,0,True),['PERF V2 / SIM','RPM 6,499','BOOST -- PSI'])
        self.assertEqual(m.frame_text(6500,.5,True),['SHIFT / SIM','RPM 6,500','BOOST -- PSI'])
    def test_zero_is_valid_not_missing(self):
        self.assertEqual(m.frame_text(0,0),['PERF V2','RPM 0','BOOST -- PSI'])
if __name__=='__main__':unittest.main()
