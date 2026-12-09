import hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from prepare_public21_upgrade import verify_combined,CANDIDATE

class EvidenceGate(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.root=Path(self.tmp.name);self.e=self.root/'evidence';self.repo=self.root/'repo'
  (self.e/'combined').mkdir(parents=True);(self.repo/'src').mkdir(parents=True);(self.repo/'tools').mkdir()
  ids={}
  for name in ('src/renderer.cpp','tools/supra_standalone.cpp','tools/v2_native_settings.cpp'):
   (self.repo/name).write_bytes(b'fixture source\n');ids[name]=hashlib.sha256(b'fixture source\n').hexdigest()
  self.put('implementation-source-identities.json',ids);self.put('original-production-menu.json',CANDIDATE)
  self.analysis=dict(passed=True,geometry=[230,36],full_frame_matches=10,native_hmi_process_restart=True,hud_supervisor_restart=True,
   complete_display_cleanup_changed_pixels={s+'-'+d:0 for s in ('v24-off-before-restart','v24-restored-off','v24-final-withdrawal') for d in ('hud','cluster')})
  self.clean=dict(errors=[],remaining_resources=[],resident_exit=0,receiver_exit=0)
  self.put('combined/analysis.json',self.analysis);self.put('combined/cleanup.json',self.clean);self.put('native-cleanup.json',dict(owned_emulator_stopped=True))
 def put(self,n,value):(self.e/n).write_text(json.dumps(value))
 def test_complete_evidence_is_accepted(self):verify_combined(self.e,self.repo)
 def test_missing_cleanup_fields_are_not_success(self):
  for field in self.clean:
   partial=dict(self.clean);partial.pop(field);self.put('combined/cleanup.json',partial)
   with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
 def test_partial_or_changed_display_restoration_is_refused(self):
  for value in ({},dict(self.analysis['complete_display_cleanup_changed_pixels'],**{'v24-final-withdrawal-hud':1})):
   self.put('combined/analysis.json',dict(self.analysis,complete_display_cleanup_changed_pixels=value))
   with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
 def test_ack_only_or_wrong_geometry_is_refused(self):
  for changes in (dict(full_frame_matches=0),dict(geometry=[408,132]),dict(native_hmi_process_restart=False)):
   self.put('combined/analysis.json',dict(self.analysis,**changes))
   with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
 def test_missing_or_changed_source_is_refused(self):
  identities=json.loads((self.e/'implementation-source-identities.json').read_text());self.put('implementation-source-identities.json',{})
  with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
  self.put('implementation-source-identities.json',identities);(self.repo/'src/renderer.cpp').write_bytes(b'new source\n')
  with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
 def test_other_production_package_or_running_emulator_is_refused(self):
  self.put('original-production-menu.json',{})
  with self.assertRaises(ValueError):verify_combined(self.e,self.repo)
  self.put('original-production-menu.json',CANDIDATE);self.put('native-cleanup.json',dict(owned_emulator_stopped=False))
  with self.assertRaises(ValueError):verify_combined(self.e,self.repo)

if __name__=='__main__':unittest.main()
