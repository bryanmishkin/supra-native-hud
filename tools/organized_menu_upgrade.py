#!/usr/bin/env python3
"""Exact installed My Vehicle menu to organized menu; offline by default."""
import json
from v22_menu_install import FILES, DEST, main, sha, need
from v23_menu_upgrade import MenuUpgrade as PreviousMenuUpgrade
from minimal_menu_upgrade import CANDIDATE as BASELINE

CANDIDATE = {
    'libSupraV22Settings.so': 'fecc51805e22c4e63b4977ca2439115ecec823371d546f0357f22ff8ab7d4d99',
    'SupraV22Settings_ALL_Texts.zip': 'ab2cc741258e1e50640513f6caa7e3a52e227898c112b3a8016011f31f0c44f3',
    'SupraV22Settings_ALL_Images.zip': 'fca5e0029a9c45253e3e0c175a93c35828e79a1e621829155264917421d277d3',
    'SupraV22Settings.manifest': '97cc9e1a506de1d6ef768cf914e1a4efc2294a8326d43faf691e902a280d13a3',
    'SupraV22Settings.xml': '575e4ee8fb75f1f7a9ead6202399e1423b5532a86cf8c57694c938066b8636b3',
}


def load_package(package):
    m = json.loads((package / 'menu-install.json').read_text())
    need(m.get('format') == 'supra-organized-menu-upgrade-1' and m.get('destination') == DEST,
         'Wrong organized menu contract')
    need(m.get('baseline') == BASELINE and m.get('sha256') == CANDIDATE,
         'Not the reviewed exact organized menu pair')
    need(m.get('instrumented') is False, 'Rehearsal menu refused')
    for folder, expected in ((package, CANDIDATE), (package / 'rollback', BASELINE)):
        for name, digest in expected.items():
            p = folder / name
            need(not p.is_symlink() and p.is_file() and sha(p.read_bytes()) == digest,
                 'Changed menu bytes: ' + name)
    return m


class MenuUpgrade(PreviousMenuUpgrade):
    stage_label = 'organized'
    baseline_label = 'minimal-my-vehicle'

    def load(self, package):
        return load_package(package)

    def baseline(self):
        return BASELINE


if __name__ == '__main__':
    main(MenuUpgrade, load_package)
