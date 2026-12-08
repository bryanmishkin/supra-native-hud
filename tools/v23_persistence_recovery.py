#!/usr/bin/env python3
"""Recover the owner-accepted V2.3 trial after a later, dormant boot.

Offline by default. Uses the installed, pinned persistence helper; uploads no
code, never launches HUD/factory services, never reboots, and never clears a fault.
This is an explicit operator acceptance of the documented trial, not a claim
that the missing machine radio acknowledgement has subsequently been observed.
"""
import argparse
import json
from pathlib import Path
from v2_upgrade import Upgrade, ROOT, STATE, TOKENS, need, sha
from v22_menu_install import MenuTarget
from v23_menu_upgrade import MenuUpgrade
from run_v1_validation import Remote

KIT_SHA = '6d375d20339d297e68ddf3d05608da33ef3c1119129428cbe84d469d5ddf10cd'
MENU_SHA = 'ae4ed5cdbf679eb0d86d8259e26458225651a5758ddf0bf67d7a92c11be482ab'
HELPER = ROOT + '/supra-persistent-state-qnx'
HELPER_SHA = '18654d2f2e602236bdc0108cb4264abd517113e4d7460600a415aed9e3b6695a'
ACCEPTANCE = 'Owner confirmed V2.3 startup/update and both visual factory returns; machine radio acknowledgement remains unrecorded.'


class Recovery:
    def __init__(self, backend, upgrade, menu):
        self.b, self.u, self.m = backend, upgrade, menu

    def markers(self):
        # MenuTarget.exists includes symlinks, including dangling links.
        for name in ('disabled', 'armed'):
            need(not self.b.exists(ROOT + '/' + name), 'Unexpected ' + name + '; preserve it')
        need(self.b.regular(ROOT + '/consumed') == TOKENS['consumed'], 'Consumed trial differs')
        if self.b.exists(ROOT + '/enabled'):
            need(self.b.regular(ROOT + '/enabled') == TOKENS['enabled'], 'Unknown enable marker')
            return True
        return False

    def inspect(self):
        need(b'QNX hu-omap 6.5.0' in self.b.run('uname -a'), 'Wrong target')
        self.u.verify('v2')
        self.u.staged()
        self.m.verify()
        self.m.original(self.m.backup)
        need(sha(self.b.regular(HELPER)) == HELPER_SHA, 'Persistence helper differs')
        need(b'rdonly' in self.b.run('df -g /fs/sda0'), 'Menu filesystem is not read-only')
        if self.markers():
            return {'already_enabled': True, 'runtime_verified': False}
        # This recovery is for the next inactive boot, not a running failed trial.
        for name in ('trial-boot', 'activating', 'launch', 'ready', 'factory.sock'):
            need(not self.b.exists(STATE + '/' + name), 'Active or unresolved runtime: ' + name)
        processes = self.b.run('pidin ar').decode('utf-8', 'replace')
        need('supra-resident-qnx' not in processes and 'supra-standalone-parked-qnx' not in processes,
             'HUD process still present; dormant recovery is inapplicable')
        for role in ('nav', 'hmi'):
            data = self.b.regular(ROOT + '/last-gate-' + role + '.status').decode('ascii')
            fields = dict(line.split('=', 1) for line in data.splitlines())
            need(fields.get('role') == role and fields.get('event') == 'not-armed-or-enabled'
                 and fields.get('pid', '').isdigit(), 'Unexpected startup decision for ' + role)
        return {'already_enabled': False, 'dormant_missing_enable_verified': True,
                'runtime_verified': False}

    def enable(self, owner_accepted):
        need(owner_accepted, 'Explicit recorded-trial acceptance required')
        result = self.inspect()
        if result['already_enabled']:
            return dict(result, changed=False)
        need(not self.markers(), 'Activation changed during inspection; inspect again')
        # Existing helper uses O_EXCL, fsync and sync. Never remove an unknown or
        # partial marker following an error/disconnect; preserve and inspect it.
        need(self.b.run(HELPER + ' commit') == b'STATE_SAVED\n', 'Unknown commit outcome; retain evidence')
        need(self.markers(), 'Persistent enable readback missing')
        return dict(result, changed=True, persistent_enable_verified=True,
                    owner_acceptance=ACCEPTANCE, next_normal_boot_required=True,
                    restart_performed=False, runtime_verified=False)

    def verify_running(self):
        """Read-only completion check after the owner's ordinary restart.

        Reuse the production health/progression checks, not the trial's
        five-minute/radio-counter acceptance gate. Never infer a restart or
        visible output from a saved marker or an earlier observation.
        """
        need(self.inspect()['already_enabled'], 'Persistent enable is not saved')
        health = self.u.preflight('v2')
        return dict(health, persistent_enable_verified=True, runtime_verified=True,
                    target_writes=False, restart_verified=False, visual_verified=False,
                    road_endurance_verified=False, machine_radio_pass_claimed=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase', choices=('inspect', 'enable', 'verify-running'))
    p.add_argument('--hud-kit', type=Path, required=True)
    p.add_argument('--menu-package', type=Path, required=True)
    p.add_argument('--execute', action='store_true')
    p.add_argument('--owner-accepted-recorded-trial', action='store_true')
    p.add_argument('--ssh-socket', type=Path)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    need(sha((a.hud_kit / 'manifest.json').read_bytes()) == KIT_SHA, 'Wrong V2.3 kit')
    need(sha((a.menu_package / 'menu-install.json').read_bytes()) == MENU_SHA, 'Wrong menu package')
    if not a.execute:
        print(json.dumps({'offline': True, 'phase': a.phase, 'target_changed': False,
                          'activation_command': HELPER + ' commit' if a.phase == 'enable' else None,
                          'acceptance_basis': ACCEPTANCE, 'no_automatic_connection': True,
                          'new_authorized_parked_session_required': True}))
        return
    need(a.ssh_socket and a.output and not a.output.exists(), 'Verified connection and new evidence directory required')
    b = MenuTarget(Remote(a.ssh_socket, '169.254.199.119'), a.output)
    u = Upgrade(b, a.hud_kit)
    recovery = Recovery(b, u, MenuUpgrade(b, a.menu_package, u))
    (a.output / 'acceptance-basis.json').write_text(json.dumps({
        'owner_accepted_recorded_trial': a.owner_accepted_recorded_trial,
        'basis': ACCEPTANCE, 'machine_radio_pass_claimed': False}, indent=2) + '\n')
    if a.phase == 'enable':
        result = recovery.enable(a.owner_accepted_recorded_trial)
    elif a.phase == 'verify-running':
        result = recovery.verify_running()
    else:
        result = recovery.inspect()
    (a.output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
