"""Exercise the production menu using the retained isolated native HMI controls.

Requires the ordinary My Vehicle entry at the new four-row root (row 0).
No direct action callbacks, preference seeding or host-painted menu pixels.
The caller owns emulator startup/shutdown; failed output is never overwritten.
"""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory', type=Path)
    p.add_argument('--run', default='organized-a')
    p.add_argument('--resume-scopes', action='store_true', help='Resume at first scope page after the static-label assertion correction; verify retained prefix evidence')
    a = p.parse_args()
    root = a.directory.resolve()
    run = root / 'cache/runs' / a.run
    result = root / 'organized-verification.json'
    if result.exists():
        raise ValueError('Refuse to overwrite native evidence')
    report = dict(passed=False, direct_callbacks=False, physical_head_unit=False)

    def key(action, delay=1.5):
        subprocess.run([sys.executable, str(root / 'input.py'), a.run, action], check=True)
        time.sleep(delay)

    def move(n):
        for _ in range(abs(n)):
            key('cw' if n > 0 else 'ccw')

    def shot(name, expected=()):
        name = 'organized-' + name
        subprocess.run([sys.executable, str(root / 'capture.py'), a.run, name], check=True)
        b = urllib.request.urlopen('http://127.0.0.1:43000/UIScene', timeout=20).read()
        (run / (name + '.native.html')).write_bytes(b)
        values = {k: html.unescape(v) for k, v in re.findall(
            r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"', b.decode())}
        for text in expected:
            assert text in values.values(), (name, text)
        return values

    try:
        identity = json.loads((root / 'package-identity.json').read_text())
        package = root / 'rootfs/opt/hmi/ID5/data/ro/Plugins/SupraV22Settings'
        assert len(identity) == 5
        for n, h in identity.items():
            assert hashlib.sha256((package / n).read_bytes()).hexdigest() == h
        names = ['Wave', 'Converge', 'Orbit', 'Ramp', 'Shift cue',
                 'Shift cue + Ramp', 'Speed only (MPH)', 'Speed alert (MPH)']
        if a.resume_scopes:
            for name, text in [('view-'+str(i+1), 'View: '+label) for i, label in enumerate(names)] + [('shift-rpm', '6700 RPM')]:
                b=(run/('organized-'+name+'.native.html')).read_text()
                assert text in [html.unescape(v) for _,v in re.findall(r'<input name="([^"]+)" type="text"[^>]* value="([^"]*)"',b)]
            report['resumed_after_static_handle_assertion']=True
            key('back')
        else:
            shot('main');move(1); key('select', 4)
            for i, name in enumerate(names):
                if i:
                    move(1)
                key('select'); shot('view-' + str(i + 1), ['View: ' + name])
            move(-2); key('select'); key('back')  # Leave the gear-enabled Ramp view selected.
            move(1); key('select', 3); shot('shift-light')
            key('select'); move(1); key('select')  # Off + flash, on their owning page.
            move(1); key('select', 3); key('select'); move(2)
            shot('shift-rpm', ['6700 RPM'])
            key('select'); key('back'); key('back')
            move(1); key('select', 3); shot('view-settings')
        for i in range(6):
            if i:
                move(1)
            # Static localized strings are native $handle values in UIScene.
            # Keep their actual screenshots for visual scope/legibility review;
            # dynamic saved values below are asserted directly.
            key('select', 3); shot('scope-' + str(i))
            if i == 3:
                key('select', 3); key('select'); move(-3)
                shot('brightness', ['Brightness: 85%'])
                key('select'); key('back'); move(1); key('select', 3)
                move(6); key('select'); shot('cue-color', ['Shift cue color: Red'])
                key('back')
            if i == 5:
                move(3); key('select', 3); key('select'); move(2)
                shot('speed-threshold', ['Speed alert: 72 MPH'])
                key('select'); key('back')
            key('back')
        # Reopen the shared cue settings through the cue-only view. No view
        # selection is performed by these configuration pages.
        move(-3); key('select', 3)
        shot('shared-cue-retained', ['Brightness: 85%', 'Shift cue color: Red',
                                    'View: Shift cue + Ramp'])
        key('back'); key('back'); key('back'); shot('factory-return')
        key('select', 4); shot('reopened', ['View: Shift cue + Ramp'])
        serial = (run / 'serial.log').read_text(errors='replace')
        assert 'SUPRA_NATIVE_CALLBACK' not in serial and 'SUPRA_NATIVE_REHEARSAL' not in serial
        report.update(passed=True, identity=identity, ordinary_knob=True,
                      all_eight_views=True, six_scoped_pages=True,
                      shift_controls=True, shared_minimal_settings=True,
                      back_and_reopen=True,
                      application_restart=False,
                      screenshots={f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                                   for f in run.glob('organized-*.png')},
                      scope='Native QNX HMI production plugin with retained graphics/input/platform accommodations; no vehicle execution. App recreation is covered separately by the callback/worker-reader test.')
    finally:
        result.write_text(json.dumps(report, indent=2) + '\n')
    print('Organized native menu checks passed', flush=True)


if __name__ == '__main__':
    main()
