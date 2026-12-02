import json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from summarize_v2_sport_trial import summarize
class SummaryTests(unittest.TestCase):
 def report(self,rows,result=None):
  if result is None:result={'reason':'duration_complete','cleanup_verified':True,'shared_instance_preserved':True}
  return summarize('\n'.join(json.dumps(r) for r in rows).encode(),json.dumps(result).encode(),'synthetic')
 def test_availability_and_loss_not_calibration(self):
  rows=[dict(factory_sport=True,power_valid=True,torque_valid=True,power=403.2,torque=320),dict(factory_sport=True,power_valid=False,torque_valid=True,power=999,torque=0)]
  r=self.report(rows);self.assertEqual(r['power']['availability_losses'],1);self.assertEqual(r['power']['maximum'],403.2);self.assertEqual(r['torque']['minimum'],0);self.assertFalse(r['calibration_verified']);self.assertFalse(r['visual_cleanup_confirmed'])
 def test_missing_data_not_success(self):
  r=self.report([]);self.assertEqual(r['power']['available'],0);self.assertIsNone(r['power']['minimum']);self.assertIsNone(r['rpm_monotonic']);self.assertFalse(r['all_requests_acknowledged'])
 def test_ack_and_cleanup_separate(self):
  r=self.report([{'request':1},{'ack':1}],{'reason':'cleanup_failed','cleanup_verified':False,'shared_instance_preserved':True});self.assertTrue(r['all_requests_acknowledged']);self.assertFalse(r['worker_reported_cleanup'])
  self.assertFalse(self.report([{'request':1},{'request':2},{'ack':1}])['all_requests_acknowledged'])
 def test_clock_reversal_reported(self):
  self.assertFalse(self.report([{'sample_ms':200},{'sample_ms':100}])['rpm_monotonic'])
 def test_invalid_data_rejected(self):
  for value in (float('nan'),float('inf'),-1,2001,True):
   with self.assertRaises(ValueError):self.report([dict(factory_sport=True,power_valid=True,power=value,torque_valid=False)])
  with self.assertRaises(ValueError):self.report([dict(factory_sport=True,power_valid='true',torque_valid=False)])
 def test_combined_gear_pressure_are_separate_from_live_proof(self):
  r=self.report([dict(factory_gear=True,raw=7,mapped=True,gear_sample_ms=100),dict(v2_frame=True,boost_visible=True,boost_psi=14.5),dict(v2_frame=True,boost_visible=False,boost_psi=None)])
  self.assertEqual(r['gear']['raw_code_counts'],{'7':1});self.assertFalse(r['gear']['vehicle_mapping_verified']);self.assertFalse(r['gear']['display_freshness_verified'])
  self.assertEqual(r['boost']['visible_records'],1);self.assertEqual(r['boost']['maximum'],14.5)
  self.assertFalse(r['boost']['calibration_verified']);self.assertEqual(r['rpm_samples'],0)
 def test_invalid_combined_records_rejected(self):
  for row in [dict(factory_gear=True,raw=256,mapped=True,gear_sample_ms=1),dict(factory_gear=True,raw=7,mapped='yes',gear_sample_ms=1),dict(v2_frame=True,boost_visible=True,boost_psi=float('nan'))]:
   with self.assertRaises(ValueError):self.report([row])
if __name__=='__main__':unittest.main()
