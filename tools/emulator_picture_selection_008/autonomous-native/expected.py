"""Independent expected pixels for the isolated autonomous native research component."""
import sys,struct
from pathlib import Path
from PIL import ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from verify_hud_perf_bitmap_008 import render
MAGIC=0x33445548
FIELDS=['magic','version','widget','phase','frames','ticks','divider','limit','property','wrapper_original','wrapper_b','wrapper_c','bitmap_original','bitmap_b','bitmap_c','pixels_original','pixels_b','pixels_c','owner_original','owner_b','owner_c','held_original','held_b','held_c','zero','allocations','frees','owned_bytes','live_gpu_images','private_owners','error','cleanup_count','starts','displayed_frame','gpu_recreates','active','inactive','inactive_usecount','last_return','reentrant','tick_progress','tick_entries','tick_returns','control_entries','last_event','last_data','native_tls','cc_active','cc_alternate','cc_id','cc_queries']
STATE_BYTES=len(FIELDS)*4
STATE_OFFSET=0x30

def decode_state(raw):
 if len(raw) not in (164,184,188,STATE_BYTES):raise ValueError('Wrong state size')
 state=dict(zip(FIELDS,struct.unpack('<'+'I'*(len(raw)//4),raw)))
 if state['magic']!=MAGIC or state['version']!=1:raise ValueError('Unexpected state identity')
 return state

def expected_frame(frame):
 if type(frame) is not int or not 0<=frame<65536:raise ValueError('Expected16bit frame')
 im=render(0).convert('RGBA');d=ImageDraw.Draw(im)
 d.rectangle((20,116,187,129),fill=(0,0,0,255))
 for bit in range(16):
  c=95 if frame>>bit&1 else 0
  d.rectangle((20+bit*10,119,27+bit*10,126),fill=(c,c,c,255))
 d.rectangle((20,8,347,23),fill=(0,0,0,255))
 x=20+(frame%32)*10;d.rectangle((x,8,x+7,23),fill=(95,95,95,255))
 return im

def decode_frame(crop):
 if crop.size!=(408,132):raise ValueError('Expected complete408x132 crop')
 image=crop.convert('RGB');n=0
 for bit in range(16):
  c=image.getpixel((23+bit*10,122))
  if c==(95,95,95):n|=1<<bit
  elif c!=(0,0,0):raise ValueError('Barcode pixel mismatch')
 return n
