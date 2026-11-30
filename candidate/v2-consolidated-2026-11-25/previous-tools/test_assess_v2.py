import unittest,copy
from assess_v2_observations import assess
class Tests(unittest.TestCase):
 def valid(self):
  f=dict(windshield_full_pair=True,right_rail_complete=True,factory_unchanged=True,protocol_clean=True,visual_clear=True)
  return dict(baseline=dict(parked=True,identity_008_verified=True,fifteen_files_verified=True,v1_cooperative_stop=True,both_displays_normal=True,factory_overlays_closed=True,candidate_target_audited=True),extent={'64':f.copy(),'68':dict(f,attempted=True)},demo=dict(tail_width=68,synthetic_only=True,single_lamp=True,factory_unchanged=True,both_displays_observed=True,protocol_clean=True,visual_clear=True,no_visible_dropouts=True,video_half_period_ms=[250,249,251,250]),rpm=dict(tail_width=68,real_rpm=True,readable=True,factory_unchanged=True,no_visible_dropouts=True,protocol_clean=True,visual_clear=True,sample_gap_ms=[250,240,260,250],sample_age_at_ack_ms=[25,24,26,25]),restoration=dict(fifteen_files_unchanged=True,v1_visible=True,rpm_frames_advancing=True,heartbeat_advancing=True,healthy_supervisor=True,both_displays_normal=True,owned_resources_absent=True))
 def test_missing(self):self.assertFalse(assess({})['compact_parked_gate_pass'])
 def test_valid(self):self.assertTrue(assess(self.valid())['compact_parked_gate_pass']);self.assertFalse(assess(self.valid())['production_road_use_approved'])
 def test_clipped(self):
  o=self.valid();o['extent']['68']['right_rail_complete']=False;self.assertEqual(assess(o)['selected_tail_width'],64);self.assertFalse(assess(o)['compact_parked_gate_pass'])
 def test_no_control(self):
  o=self.valid();o['extent']['64']['windshield_full_pair']=False;self.assertIsNone(assess(o)['selected_tail_width'])
 def test_fallback(self):
  o=self.valid();o['extent']['68']['right_rail_complete']=False;o['demo']['tail_width']=o['rpm']['tail_width']=64;self.assertTrue(assess(o)['compact_parked_gate_pass'])
 def test_flash_late(self):
  o=self.valid();o['demo']['video_half_period_ms'][-1]=375;self.assertFalse(assess(o)['flash_optical_pass'])
 def test_nan(self):
  o=self.valid();o['demo']['video_half_period_ms'][-1]=float('nan');self.assertFalse(assess(o)['flash_optical_pass'])
 def test_dropouts(self):
  o=self.valid();o['demo']['no_visible_dropouts']=False;self.assertFalse(assess(o)['flash_optical_pass'])
 def test_stale(self):
  o=self.valid();o['rpm']['sample_gap_ms'][-1]=327;self.assertFalse(assess(o)['rpm_optical_pass'])
 def test_ack_age(self):
  o=self.valid();o['rpm']['sample_age_at_ack_ms'][-1]=301;self.assertFalse(assess(o)['rpm_optical_pass'])
 def test_missing_ack_age(self):
  o=self.valid();del o['rpm']['sample_age_at_ack_ms'];self.assertFalse(assess(o)['rpm_optical_pass'])
 def test_cleanup(self):
  o=self.valid();o['restoration']['v1_visible']=False;self.assertFalse(assess(o)['compact_parked_gate_pass'])
 def test_unsigned(self):
  o=self.valid();o['baseline']['candidate_target_audited']=False;self.assertFalse(assess(o)['compact_parked_gate_pass'])
 def test_gear_boost(self):self.assertFalse(assess(self.valid())['all_requested_telemetry_verified'])
 def fallback(self):
  o=self.valid();o['demo']['tail_width']=o['rpm']['tail_width']=64;return o
 def test_68_uncertain_never_falls_back(self):
  for k in ('protocol_clean','visual_clear','factory_unchanged'):
   for v in (False,None,'true',1):
    with self.subTest(field=k,value=v):
     o=self.fallback();o['extent']['68'][k]=v;r=assess(o);self.assertIsNone(r['selected_tail_width']);self.assertFalse(r['compact_parked_gate_pass'])
 def test_68_missing_cleanup(self):
  o=self.fallback();del o['extent']['68']['protocol_clean'];self.assertIsNone(assess(o)['selected_tail_width'])
 def test_68_missing_optical_observation(self):
  o=self.fallback();o['extent']['68']['right_rail_complete']=False;del o['extent']['68']['windshield_full_pair'];self.assertIsNone(assess(o)['selected_tail_width'])
 def test_68_explicitly_not_attempted(self):
  o=self.fallback();o['extent']['68']={'attempted':False};self.assertTrue(assess(o)['compact_parked_gate_pass'])
 def test_68_missing_attempt_declaration(self):
  o=self.fallback();o['extent']['68']={};self.assertIsNone(assess(o)['selected_tail_width'])
 def test_68_conflicting_attempt_declaration(self):
  o=self.fallback();o['extent']['68']['attempted']=False;self.assertIsNone(assess(o)['selected_tail_width'])
 def test_malformed_records(self):
  for o in (None,[],True,123,{'extent':{'68':None}},{'baseline':[]},{'rpm':'bad'}):
   with self.subTest(record=o):
    r=assess(o);self.assertFalse(r['compact_parked_gate_pass']);self.assertTrue(r['admission_blockers'])
 def test_malformed_optional_section(self):
  o=self.valid();o['gear']=[];self.assertFalse(assess(o)['compact_parked_gate_pass'])
 def test_width_type(self):
  for section in ('demo','rpm'):
   o=self.valid();o[section]['tail_width']=68.0;self.assertFalse(assess(o)['compact_parked_gate_pass'])
 def test_duplicate_sample_gap(self):
  o=self.valid();o['rpm']['sample_gap_ms'][-1]=0;self.assertFalse(assess(o)['rpm_optical_pass'])
 def test_huge_numeric(self):
  o=self.valid();o['rpm']['sample_gap_ms'][-1]=10**1000;self.assertFalse(assess(o)['rpm_optical_pass'])
 def test_telemetry_not_validated_without_identity(self):
  o=self.valid();o['baseline']['identity_008_verified']=False;o['gear']=dict(independently_verified_manual_1_to_6=True,freshness_and_neutral_verified=True);o['boost']=dict(independent_pressure_reference=True,range_and_units_verified=True,freshness_verified=True);self.assertFalse(assess(o)['all_requested_telemetry_verified'])
if __name__=='__main__':unittest.main()
