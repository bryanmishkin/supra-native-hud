"""Negative controls for the independent evidence checker."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
from PIL import Image
spec=importlib.util.spec_from_file_location('native_analyze',Path(__file__).with_name('analyze.py'))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class EvidenceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for d,size in [('hud',(480,240)),('cluster',(1280,480))]:Image.new('RGB',size).save(self.root/f'{d}.png')
  frames=[]
  for i in range(3):
   expected=Image.new('RGB',(408,132),(i+1,0,0));expected.save(self.root/f'source-{i}.png')
   full=Image.new('RGB',(480,240));full.paste(expected,(36,54));full.save(self.root/f'frame-{i}.png')
   frames.append(dict(frame=i,monotonic=i,hud=f'frame-{i}.png',expected=f'source-{i}.png'))
  (self.root/'original.bin').write_bytes(b'original');(self.root/'launch.json').write_text(json.dumps({'argv':['qemu','isolated-copy']}))
  self.events=[dict(event='sample',phase='running',monotonic=i,completed_frame=i,allocations=2+i,frees=i,owned_bytes=430848,live_gpu_images=2,private_owners=2) for i in range(3)]
  self.events.append(dict(event='stopped',monotonic=3,allocations=4,frees=4,owned_bytes=0,live_gpu_images=0,private_owners=0))
  scenarios=[]
  for name,kind,events in [('radio','factory-coexistence',['yielded','resumed']),('stall','failure-recovery',['timeout','cleared','resumed'])]:
   self.events.extend(dict(event=e,scenario=name) for e in events)
   scenarios.append(dict(name=name,kind=kind,required_events=events,comparisons=[dict(label=name,actual='hud.png',expected='hud.png')]))
  self.manifest=dict(requirements=dict(exact_unique_frames=3,duration_seconds=2,native_completed_hz=1,memory_warmup_seconds=0),frames=frames,telemetry='events.jsonl',cleanup={d:dict(before=f'{d}.png',after=f'{d}.png') for d in ('hud','cluster')},scenarios=scenarios,original_files=[dict(path='original.bin',sha256=module.sha(self.root/'original.bin'))],execution=dict(debugger_attached=False,host_runtime_memory_writes=0,host_directed_native_calls=0,native_loop_in_guest=True,physical_vehicle_contact=False,launch_record='launch.json'))
 def tearDown(self):self.tmp.cleanup()
 def check(self):
  (self.root/'events.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in self.events));p=self.root/'manifest.json';p.write_text(json.dumps(self.manifest));return module.analyze(p)
 def test_valid_synthetic_evidence(self):self.assertTrue(self.check()['accepted'])
 def test_one_wrong_pixel_rejected(self):
  p=self.root/'frame-1.png';im=Image.open(p);im.putpixel((100,100),(255,255,255));im.save(p);self.assertFalse(self.check()['rendering']['verified'])
 def test_memory_growth_rejected(self):
  self.events[2]['owned_bytes']+=4;self.assertFalse(self.check()['memory']['verified'])
 def test_unreleased_owner_rejected(self):
  self.events[3]['private_owners']=1;self.assertFalse(self.check()['memory']['verified'])
 def test_counter_stall_rejected(self):
  for r in self.events[:3]:r['completed_frame']=0
  self.assertFalse(self.check()['native_completion_rate']['verified'])
 def test_missing_recovery_rejected(self):
  self.events=[r for r in self.events if not(r.get('scenario')=='stall' and r['event']=='resumed')];self.assertFalse(self.check()['accepted'])
 def test_debugger_execution_rejected(self):
  self.manifest['execution']['debugger_attached']=True;self.assertFalse(self.check()['accepted'])
 def test_modified_original_rejected(self):
  (self.root/'original.bin').write_bytes(b'modified');self.assertFalse(self.check()['accepted'])
if __name__=='__main__':unittest.main()
