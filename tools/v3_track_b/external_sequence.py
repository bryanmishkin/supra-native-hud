"""Measure stock B006/B00E composition, preserving independent teardown."""
import json,time,subprocess,sys,os
from pathlib import Path

def exercise(ctx):
 out=ctx['out'];source=Path(__file__).parent
 env=dict(os.environ,HUD_WORKSPACE=str(ctx['root']),HUD_REPLAY_EVIDENCE=str(out),STOCK_SWAP_WORK=str(ctx['work']))
 gf=(out/'guidance-transactions.log').open('w');g=subprocess.Popen([sys.executable,str(source/'guidance_control.py')],env=env,stdout=gf,stderr=gf)
 try:
  deadline=time.monotonic()+35
  while not (out/'guidance-ready').exists():
   assert g.poll() is None,'Guidance exited before hold'
   if time.monotonic()>deadline:raise TimeoutError('Guidance not ready')
   time.sleep(.1)
  ctx['shot']('guidance-alone')
  for label in ['simultaneous','popup-alone']:
   p=out/label;p.mkdir()
   with (p/'client.log').open('w')as f:
    subprocess.run([sys.executable,str(source/'popup_control.py')],env=dict(env,HUD_REPLAY_EVIDENCE=str(p)),stdout=f,stderr=f,check=True,timeout=50)
   ctx['shot'](label+'-withdrawn')
   if label=='simultaneous':
    (out/'release-guidance').write_text('release');g.wait(timeout=30);assert g.returncode==0;ctx['shot']('guidance-withdrawn')
 finally:
  (out/'release-guidance').write_text('release')
  if g.poll() is None:
   try:g.wait(timeout=30)
   except subprocess.TimeoutExpired:g.terminate();g.wait(timeout=20)
  gf.close()
  (out/'external-sequence.json').write_text(json.dumps({'debugger_attached':False,'guidance_exit':g.returncode,'scope':'Simultaneous existing B006 custom road-image and B00E popup consumers. No geometry modifications or TestBmp selection.'},indent=2))
