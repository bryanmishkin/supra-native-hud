"""Independently correlate the first native warning return with its upload pixels."""
import argparse,hashlib,json,struct,sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from ric_rle32 import decode_bgra

def audit(run):
 scene=run/'scene';w=json.loads((scene/'external-warning.json').read_text());r=w['first_return']
 app=json.loads((run/'patch-application.json').read_text());m=json.loads((Path(app['build'])/'patches.json').read_text())
 mb=dict(zip(m['mailbox']['fields'],struct.unpack('<'+'I'*len(m['mailbox']['fields']),(scene/'warning-return-stable-mailbox.bin').read_bytes())))
 st=dict(zip(m['state']['fields'],struct.unpack('<51I',(scene/'warning-return-stable-state.bin').read_bytes())))
 generation=mb['warning_resume_generation'];previous=mb['warning_resume_previous']
 assert generation==r['generation']==mb['generation']==mb['accepted']==st['displayed_frame']
 assert previous==r['previous_displayed_generation'] and previous<generation
 assert mb['warning_resume_count']==1 and mb['busy']==mb['rejected']==0
 assert st['phase']==1 and st['cc_hud_requested']==st['cc_hud_visible']==0
 uploads=[x for x in json.loads((scene/'external-report.json').read_text())['records'] if x['method']==3]
 assert [x['expected_generation'] for x in uploads]==list(range(1,len(uploads)+1))
 source=uploads[generation-1];old=uploads[previous-1]
 assert source==r['source'] and old==r['previous_source']
 def pixels(record):
  b=(scene/f"wire-{record['sequence']:03d}-tx.bin").read_bytes()
  assert struct.unpack('>HH',b[:4])==(0xb00e,3)
  assert hashlib.sha256(b[46:]).hexdigest()==record['encoded_sha256']
  return Image.frombytes('RGBA',(408,132),decode_bgra(b[46:],408*132),'raw','BGRA').convert('RGB').tobytes()
 expected=pixels(source);prior=pixels(old);assert expected!=prior
 obs=r['stable_pixel_observation'];assert obs['state']['state']['displayed_frame']==generation
 cap=obs['capture'];png=scene/(cap['label']+'-hud.png')
 assert hashlib.sha256(png.read_bytes()).hexdigest()==cap['exports']['hud']['sha256']
 actual=Image.open(png).convert('RGB').crop((36,54,444,186)).tobytes();assert actual==expected
 active=[o for o in w['observations'] if o['blocked']]
 assert cap['exports']['hud']['mtime_ns']>active[-1]['read_started_ns']
 assert all(x['mailbox']['generation']==generation and x['state']['displayed_frame']==generation for x in [o['state'] for o in w['return_samples']])
 result=dict(passed=True,first_return_generation=generation,previous_displayed_generation=previous,
  last_observed_warning_generation=active[-1]['state']['mailbox']['generation'],
  first_return_is_latest_observed_during_warning=generation==active[-1]['state']['mailbox']['generation'],
  resource_id=hex(source['resource_id']),request_sequence=source['sequence'],dashboard_frame=source['frame'],
  previous_dashboard_frame=old['frame'],rgb_sha256=hashlib.sha256(actual).hexdigest(),
  actual_screenshot=str(png.resolve()),complete_408x132_pixels_equal_wire=True,pixels_differ_from_pre_warning=True,
  native_generation_frozen_until_png_correspondence=True,
  scope='First native property replacement after the captured refuel warning, with source generation held stable while verifying asynchronous display export. No physical timing or all-alert claim.')
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
 result=audit(a.run);output=a.output or a.run/'scene/warning-return-acceptance.json'
 # A separate review must never overwrite its source evidence or a prior review.
 with output.open('x' if a.output else 'w') as f:f.write(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
