"""External stock lifecycle with no debugger or receiver-memory access."""
import json,time,subprocess,sys,os
from pathlib import Path

def exercise(ctx):
 out=ctx['out'];cases=[]
 try:
  for i,selector in enumerate([0x5c,0x5c,0x5d,0x5d,0x5c,0x5d]*2):
   ctx['exchange'](bytes([0x31,1,0xa1,2,selector,0,0,0]));time.sleep(1);ctx['shot'](f'factory-{i:02d}')
   cases.append({'index':i,'selector':hex(selector)})
  ctx['exchange'](bytes.fromhex('3102a102'));time.sleep(3);ctx['shot']('factory-cleared')
  subprocess.run([sys.executable,str(Path(__file__).with_name('guidance_control.py'))],env=dict(os.environ,HUD_WORKSPACE=str(ctx['root']),HUD_REPLAY_EVIDENCE=str(out),STOCK_SWAP_WORK=str(ctx['work'])),check=True,stdout=(out/'guidance-transactions.log').open('w'))
 finally:
  (out/'external-sequence.json').write_text(json.dumps({'debugger_attached':False,'factory_cases':cases,'scope':'Separate factory 408x132 selection and custom 230x36 Guidance replacement. No namespace bridge asserted.'},indent=2)+'\n')
