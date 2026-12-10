"""Native knob inputs and separately labeled simulated telemetry controls."""
from profile_bridge import decode_minimal
import html,re,urllib.request

def exercise(g):
 key,prefs,snapshot,wait=(g[x] for x in ('key','prefs','snapshot','wait'))
 def move(n):
  for _ in range(abs(n)):key('cw' if n>0 else 'ccw',.35)
 def saved(**expected):
  def current():
   b=g['bridge'].latest.get('minimal-display')
   return bool(b and all(decode_minimal(b)[k]==v for k,v in expected.items()))
  wait(current,65)
 def choice(index):move(-20);move(index);key('select')
 g['start_resident'](1);wait(lambda:len(g['uploads'])>=4,25);snapshot('minimal-full-default',4)
 move(4);key('select',4);move(4);key('select');prefs(style=5);snapshot('minimal-shift-only',4)
 move(1);key('select');prefs(style=6);snapshot('minimal-ramp',4)
 move(1);key('select');prefs(style=7);snapshot('minimal-speed',4)
 move(1);key('select');prefs(style=8);snapshot('minimal-alert-below',3)
 g['speed_kph'](116);snapshot('minimal-alert-crossing',4)
 key('back');move(4);key('select',4);snapshot('minimal-settings',2)
 key('select',3);key('select');move(-5);saved(brightness=75);snapshot('minimal-brightness',3);key('select');key('back')
 move(1);key('select',3);choice(6);saved(cueColor=6);snapshot('minimal-cue-red-setting',2);key('back')
 move(1);key('select',3);choice(12);saved(speedColor=12);snapshot('minimal-speed-ice-blue',3);key('back')
 move(1);key('select',3);choice(6);saved(alertColor=6);g['speed_kph'](80);g['time'].sleep(1);g['speed_kph'](116);snapshot('minimal-alert-red',4);key('back')
 move(1);key('select',3);key('select');move(5);saved(limitMph=75);snapshot('minimal-threshold',3);key('select');key('back')
 move(1);key('select',3);choice(1);saved(halfMs=1000);key('back')
 move(1);key('select',3);choice(2);saved(pulses=3);g['speed_kph'](80);g['time'].sleep(1);g['speed_kph'](130);snapshot('minimal-alert-slower-three-pulses',8)
 key('back');key('back');move(-4);key('select',3);choice(5);prefs(style=6);snapshot('minimal-ramp-custom',4)
 # Existing light controls still govern the detached cue and preserve the tach.
 key('back');move(-3);key('select');prefs(enabled='off');snapshot('minimal-ramp-cue-off',3)
 key('select');prefs(enabled='on');move(1);key('select');prefs(flash='flash');snapshot('minimal-ramp-flash',4)
 key('select');prefs(flash='steady');move(-2);key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
 g['time'].sleep(12);snapshot('minimal-off-before-restart',2)
 g['stop_resident']();g['start_resident'](2);log=g['run']/'serial.log'
 wait(lambda:'SUPRA_EMULATED_RESTART_OLD_PID_GONE' in log.read_text(errors='replace'),180)
 wait(lambda:log.read_text(errors='replace').count('IDRIVE_HMI_CONTROLLER_READY')>=2,240)
 key('menu',8);wait(lambda:log.read_text(errors='replace').count('SUPRA_NATIVE_INPUT_FOCUS_READY')>=2,180)
 def scene():
  body=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=15).read().decode()
  return {k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',body)}
 key('radio',3);wait(lambda:scene().get('10003.4.Text','').startswith('$handle:'),90)
 for _ in range(12):
  if scene().get('10003.eParam_FocusRow')=='0':break
  key('ccw',1.5)
 else:raise RuntimeError('Cannot focus registered Media entry')
 move(3);key('select',4)
 def focused():
  rows=[s for s in log.read_text(errors='replace').split('SUPRA_EMULATED_RESTART_OLD_PID_GONE')[-1].splitlines() if s.startswith('SUPRA_NATIVE_STATE ')]
  return bool(rows and 'focused=1 rpmFocused=0 dashboard=0' in rows[-1])
 wait(focused,65);snapshot('minimal-restored-off',3);assert not g['resources']
 saved(brightness=75,cueColor=6,speedColor=12,alertColor=6,limitMph=75,halfMs=1000,pulses=3)
 key('select');prefs(dashboard='on',style=6,enabled='on',flash='steady');wait(lambda:g['resources'],20);snapshot('minimal-restored-ramp',4)
 # Switching back restores the original full layout and saved metric profile.
 move(4);key('select',3);choice(0);prefs(style=1);snapshot('minimal-back-to-full',4)
 key('back');move(-4);key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
 g['time'].sleep(15);snapshot('minimal-final-withdrawal',3);g['stop_resident']()
