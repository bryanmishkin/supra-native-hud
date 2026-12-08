"""Native controller-only V2.3 choices and lifecycle; shared harness owns I/O."""
def exercise(g):
    key,prefs,snapshot,wait=(g[x] for x in ('key','prefs','snapshot','wait'))
    def go(n):
        for _ in range(n):key('cw' if n>0 else 'ccw')
    def previous(n):
        for _ in range(n):key('ccw')
    g['start_resident'](1);wait(lambda:len(g['uploads'])>=4,20)
    snapshot('v23-wave-default',4)
    go(4);key('select',5);snapshot('v23-style-menu',3)
    go(1);key('select');prefs(style=2);snapshot('v23-converge',4)
    go(1);key('select');prefs(style=3);snapshot('v23-orbit',4)
    previous(2);key('select');prefs(style=1);snapshot('v23-wave-reselected',3)
    key('back');go(1);key('select',5);snapshot('v23-color-menu',3)
    key('select');prefs(color=0);snapshot('v23-color-0',3)
    for c in range(1,6):
        go(1);key('select');prefs(color=c);snapshot('v23-color-'+str(c),3)
    key('back');previous(1);key('select',5);go(2);key('select');prefs(style=3);snapshot('v23-orbit-violet',3)
    key('back');previous(4)
    # Normal four controls remain in their established positions.
    go(1);key('select');prefs(enabled='off');snapshot('v23-light-off',3)
    key('select');prefs(enabled='on');snapshot('v23-light-on',3)
    go(1);key('select');prefs(flash='flash');snapshot('v23-flashing',5)
    go(1);key('select',5);key('select');go(1);prefs(rpm=6600);snapshot('v23-threshold-above',3)
    previous(1);prefs(rpm=6500);snapshot('v23-threshold-active',5)
    go(2);prefs(rpm=6700);key('select');key('back');previous(3)
    key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
    g['time'].sleep(12);snapshot('v23-off-before-restart',2)
    g['stop_resident']();g['start_resident'](2)
    run=g['run']
    wait(lambda:'SUPRA_EMULATED_RESTART_OLD_PID_GONE' in (run/'serial.log').read_text(errors='replace'),180)
    wait(lambda:(run/'serial.log').read_text(errors='replace').count('SUPRA_NATIVE_INPUT_FOCUS_READY')>=2,180)
    wait(lambda:'focused=1 rpmFocused=0 dashboard=0' in (run/'serial.log').read_text(errors='replace').split('SUPRA_EMULATED_RESTART_OLD_PID_GONE')[-1],120)
    g['time'].sleep(5);assert not g['resources'];snapshot('v23-restored-off',3)
    key('select');prefs(dashboard='on',style=3,color=5,rpm=6700);wait(lambda:g['resources'],20);snapshot('v23-restored-orbit-violet',4)
    # Reopen both lists; the new native process must display saved choices.
    go(4);key('select',5);snapshot('v23-restored-style-menu',3);key('back');go(1);key('select',5);snapshot('v23-restored-color-menu',3)
    key('back');previous(5);key('select');prefs(dashboard='off');wait(lambda:not g['resources'],20)
    g['time'].sleep(15);snapshot('v23-final-withdrawal',3);g['stop_resident']()
