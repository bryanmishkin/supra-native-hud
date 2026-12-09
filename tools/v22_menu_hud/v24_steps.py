"""Native controller inputs only; the bridge observes original saved bytes."""
from profile_bridge import NAME,decode_profile
import html,re,urllib.request

def exercise(g):
 key,prefs,snapshot,wait=(g[x] for x in ('key','prefs','snapshot','wait'))
 def move(n):
  for _ in range(abs(n)):key('cw' if n>0 else 'ccw',.35)
 def saved(**expected):
  def current():
   b=g['bridge'].latest.get(NAME)
   if not b:return False
   p=decode_profile(b);return all(p[k]==v for k,v in expected.items())
  wait(current,65)
 g['start_resident'](1);wait(lambda:len(g['uploads'])>=4,20);snapshot('v24-wave-default',4)
 # Orbit's active shift arc intentionally overrides tach colors. Compare the
 # independently saved colors with that override off, then test it separately.
 move(1);key('select');prefs(enabled='off');snapshot('v24-wave-light-off',3)
 move(3);key('select',4);move(1);key('select');prefs(style=2);snapshot('v24-converge',4)
 move(1);key('select');prefs(style=3);snapshot('v24-orbit',4)
 key('back');move(1);key('select',4);move(12);key('select');saved(color=12);snapshot('v24-ice-blue',4)
 key('back');move(1);key('select',4);key('select',3);move(-12);move(5);key('select');saved(slots=[5,1,2,3,4]);snapshot('v24-oil',4)
 key('back');move(1);key('select',3);move(-12);move(7);key('select');saved(slots=[5,7,2,3,4]);snapshot('v24-oil-voltage',4)
 key('back');key('back');move(1);key('select',3);key('select',3);move(-15);move(1);key('select');saved(warnings=[1,7,6]);snapshot('v24-warning-white',4)
 key('back');key('back');move(-6);prefs(enabled='off');snapshot('v24-light-off',4)
 key('select');prefs(enabled='on');snapshot('v24-light-on',4)
 move(1);key('select');prefs(flash='flash');snapshot('v24-flashing',6)
 move(1);key('select',4);key('select');move(2);prefs(rpm=6700);snapshot('v24-threshold-above',4)
 key('select');key('back');move(-3);key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
 g['time'].sleep(12);snapshot('v24-off-before-restart',2)
 g['stop_resident']();g['start_resident'](2)
 log=g['run']/'serial.log'
 wait(lambda:'SUPRA_EMULATED_RESTART_OLD_PID_GONE' in log.read_text(errors='replace'),180)
 key('menu',8) # Normal controller announcement for the newly started HMI.
 wait(lambda:log.read_text(errors='replace').count('SUPRA_NATIVE_INPUT_FOCUS_READY')>=2,180)
 # Re-enter through the real registered Media row. A historical focused=1
 # line may precede a later Menu event that returned to the factory home page.
 def scene():
  body=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=10).read().decode()
  return {k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',body)}
 key('radio',3)
 wait(lambda:scene().get('10003.4.Text','').startswith('$handle:'),90)
 for _ in range(12):
  if scene().get('10003.eParam_FocusRow')=='0':break
  key('ccw',1.5)
 else:raise RuntimeError('Cannot focus registered Media entry')
 move(3);key('select',4)
 def focused_now():
  rows=[s for s in log.read_text(errors='replace').split('SUPRA_EMULATED_RESTART_OLD_PID_GONE')[-1].splitlines() if s.startswith('SUPRA_NATIVE_STATE ')]
  return bool(rows and 'focused=1 rpmFocused=0 dashboard=0' in rows[-1])
 wait(focused_now,65)
 g['time'].sleep(5);assert not g['resources'];snapshot('v24-restored-off',3)
 key('select');prefs(dashboard='on',style=3,rpm=6700);saved(color=12,slots=[5,7,2,3,4],warnings=[1,7,6])
 wait(lambda:g['resources'],20);snapshot('v24-restored-readings',5)
 # Withdrawing through the same native checkbox must restore both displays.
 key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
 g['time'].sleep(15);snapshot('v24-final-withdrawal',3);g['stop_resident']()
