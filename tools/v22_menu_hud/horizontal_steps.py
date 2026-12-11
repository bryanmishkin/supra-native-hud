"""Ordinary native knob actions; separate, disclosed RPM/gear fixture controls."""
import html
import re
import urllib.request
from profile_bridge import decode_minimal


def exercise(g):
    key,prefs,snapshot,wait=(g[x] for x in ('key','prefs','snapshot','wait'))
    def move(n):
        for _ in range(abs(n)):key('cw' if n>0 else 'ccw',.55)
    def first():move(-16)
    def scene():
        b=urllib.request.urlopen('http://127.0.0.1:43000/UIScene',timeout=20).read().decode()
        return {k:html.unescape(v) for k,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',b)}
    def saved(**expected):
        wait(lambda:bool(g['bridge'].latest.get('minimal-display') and all(
            decode_minimal(g['bridge'].latest['minimal-display'])[k]==v for k,v in expected.items())),65)
    def capture(label,seconds=3):
        snapshot(label,seconds)
        # Deep native pages discard the root's View text model. The persisted
        # style, not an off-screen root label, identifies the active HUD view.
        assert g['bridge'].latest['dashboard-style']==b'9\n',label

    g['start_resident'](1);wait(lambda:len(g['uploads'])>=4,25)
    first();move(1);key('select',4)  # Four-row root -> View.
    first();move(8);key('select');prefs(style=9)
    capture('horizontal-selected',4)
    # Real native gear decoder, original gear artwork and resident upload path.
    for name,raw in (('N',0x0c),('R',0xc0),('1',0x81),('2',0x82),('3',0x84),('4',0x88),('5',0x90),('6',0xa0),('unavailable',0xff)):
        g['set_telemetry'](gear_raw=raw);capture('horizontal-gear-'+name,3)
    g['set_telemetry'](gear_raw=0x84,rpm=4250);capture('horizontal-rpm-4250',3)
    g['set_telemetry'](rpm=6000);capture('horizontal-rpm-6000',3)
    g['set_telemetry'](rpm=6500);capture('horizontal-rpm-6500',3)

    key('back');first();move(2);key('select',3)  # Shift light controls.
    first();key('select');prefs(enabled='off');capture('horizontal-cue-disabled',3)
    key('select');prefs(enabled='on');capture('horizontal-cue-enabled',3)
    move(1);key('select');prefs(flash='flash');capture('horizontal-cue-flash',6)
    key('select');prefs(flash='steady');move(1);key('select',3);key('select');move(2)
    prefs(rpm=6700);capture('horizontal-threshold-6700',3)
    key('select');key('back');key('back');first();move(3);key('select',3)
    first();move(6);key('select',3);capture('horizontal-view-settings',2)
    first();key('select',3);key('select');move(-3);saved(brightness=85)
    capture('horizontal-brightness-85',3);key('select');key('back')
    first();move(1);key('select',3);first();move(6);key('select');saved(cueColor=6)
    g['set_telemetry'](rpm=6800);capture('horizontal-red-cue',4);key('back')
    first();move(2);key('select',3);first();move(1);key('select')
    wait(lambda:g['bridge'].latest['display-profile-v21'] and b'color=1\n' in g['bridge'].latest['display-profile-v21'],65)
    capture('horizontal-white-tach',4)
    key('back');key('back');key('back');first();move(2);key('select',3);first();move(1);key('select');prefs(flash='flash')
    capture('horizontal-saved-flash',6)
    # Explicit Dashboard Off provides a clean receiver baseline before restart.
    key('back');first();key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
    snapshot('horizontal-off-before-restart',3)
    before=g['bridge'].latest.copy();g['stop_resident']();g['start_resident'](2)
    log=g['run']/'serial.log'
    wait(lambda:'SUPRA_EMULATED_RESTART_OLD_PID_GONE' in log.read_text(errors='replace'),180)
    wait(lambda:log.read_text(errors='replace').count('IDRIVE_HMI_CONTROLLER_READY')>=2,240)
    key('menu',8)
    wait(lambda:log.read_text(errors='replace').count('SUPRA_NATIVE_INPUT_FOCUS_READY')>=2,180)
    # Allow the native focus event to finish. If Home consumed that transition,
    # re-enter through ordinary My Vehicle input, with only one input owner.
    g['time'].sleep(60)
    if 'View: Horizontal bar + gear' not in scene().values():
        key('menu',15);key('select',8);key('cw',5);key('cw',5);key('select',8)
        for _ in range(5):key('cw')
        key('select',5)
    def focused():
        rows=[s for s in log.read_text(errors='replace').split('SUPRA_EMULATED_RESTART_OLD_PID_GONE')[-1].splitlines() if s.startswith('SUPRA_NATIVE_STATE ')]
        return bool(rows and 'focused=1 rpmFocused=0 dashboard=0' in rows[-1])
    wait(focused,90);wait(lambda:g['bridge'].latest==before,65)
    capture('horizontal-restored-off',3);assert not g['resources']
    key('select');prefs(dashboard='on',style=9,enabled='on',flash='flash',rpm=6700);saved(brightness=85,cueColor=6)
    wait(lambda:g['resources'],20);capture('horizontal-restored-flash',6)
    # Back/reopen is separate from application restart persistence.
    key('back',4);snapshot('horizontal-factory-return',2)
    # Native focus-event entry can return to Home, not the My Vehicle list.
    # After returning to the interactive Home tiles, choose My Vehicle and its
    # registered Performance HUD row with ordinary controller input.
    key('select',4)
    if 'View: Horizontal bar + gear' not in scene().values():
        move(2);key('select',3);move(5);key('select',4)
    assert 'View: Horizontal bar + gear' in scene().values()
    capture('horizontal-reopened',3)
    first();key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
    snapshot('horizontal-final-withdrawal',4);g['stop_resident']()
