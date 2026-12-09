"""Pinned two-file repair core, exercised offline; no connection/activation CLI.

The backend must implement regular/read/exists/mkdir/put/replace/sync using the
existing verified session, and independently verify stopped HUD processes,
clean receiver ownership and isolated candidate target execution. Host tests
explicitly model those target-only gates. This module cannot qualify them.
"""
import json
from pathlib import Path
from prepare_handoff_recovery import CANDIDATES
from verify_installed_v241_baseline import contract
from v24_menu_upgrade import CANDIDATE as MENU, DEST
from v2_upgrade import ROOT, TOKENS, need, sha
from ramp_upgrade_settings import NAMES as PREFERENCES

FAULT = b'factory send without pre-send coverage\n'
STATUS = b'QUARANTINED: ' + FAULT + b'cleanup_proven=true\n'

class HandoffRepair:
    def __init__(self, backend, kit):
        self.b, self.kit = backend, Path(kit)
        self.baseline, self.paths = contract()
        self.raw = (self.kit / 'manifest.json').read_bytes()
        manifest = json.loads(self.raw)
        need(manifest.get('format') == 'supra-handoff-review-1', 'Wrong repair format')
        need(manifest['candidates'] == CANDIDATES, 'Unreviewed candidate')
        need(manifest['baseline'] == {n:self.baseline[n] for n in CANDIDATES}, 'Wrong rollback')
        need(manifest['paths'] == {n:self.paths[n] for n in CANDIDATES}, 'Wrong destinations')
        for version, hashes in [('candidate', CANDIDATES), ('rollback', manifest['baseline'])]:
            for name, digest in hashes.items():
                p = self.kit / version / name
                need(p.is_file() and not p.is_symlink() and sha(p.read_bytes()) == digest, 'Changed kit')
        self.stage = ROOT + '/.handoff-repair-' + sha(self.raw)[:16]

    def verify(self, version=None):
        for name, baseline in self.baseline.items():
            allowed = {baseline}
            if name in CANDIDATES:
                allowed = {CANDIDATES[name]} if version == 'candidate' else (
                    {baseline, CANDIDATES[name]} if version is None else {baseline})
            need(sha(self.b.regular(self.paths[name])) in allowed, 'Changed component: ' + name)
        for name, digest in MENU.items():
            need(sha(self.b.regular(DEST + '/' + name)) == digest, 'Changed menu: ' + name)

    def inhibited(self):
        self.b.verify_private_directory(ROOT)
        need(self.b.regular(ROOT + '/disabled') == FAULT, 'Different fault; preserve it')
        need(self.b.regular(ROOT + '/last-resident.status') == STATUS, 'Cleanup not proven')
        need(self.b.regular(ROOT + '/enabled') == TOKENS['enabled'], 'Permanent enable changed')
        need(not self.b.exists(ROOT + '/armed'), 'Pending trial')
        self.b.verify_stopped()  # Must establish absence, not stop processes.

    def preferences(self):
        values = {}
        for name in tuple(PREFERENCES) + ('display-profile', 'consumed'):
            p = ROOT + '/' + name
            body = self.b.regular(p) if self.b.exists(p) else None
            need(body is None or len(body) <= 1024, 'Oversized preference')
            values[name] = None if body is None else body.hex()
        return values

    def once(self, path, body, mode=0o600):
        if not self.b.exists(path):
            self.b.put(path, body, mode)
        need(self.b.regular(path) == body, 'Partial/unknown stage; preserve it')

    def stage_files(self):
        self.inhibited()
        self.verify('rollback')
        if not self.b.exists(self.stage):
            self.b.mkdir(self.stage)
        self.b.verify_private_directory(self.stage)
        self.once(self.stage + '/manifest.json', self.raw)
        settings = (json.dumps(self.preferences(), sort_keys=True) + '\n').encode()
        self.once(self.stage + '/settings-before.json', settings)
        self.once(self.stage + '/fault-before', FAULT)
        self.once(self.stage + '/status-before', STATUS)
        for version in ('candidate', 'rollback'):
            path = self.stage + '/' + version
            if not self.b.exists(path):
                self.b.mkdir(path)
            for name in CANDIDATES:
                self.once(path + '/' + name, (self.kit / version / name).read_bytes(), 0o700)
        self.b.sync()
        self.staged()

    def staged(self):
        self.b.verify_private_directory(self.stage)
        need(self.b.regular(self.stage + '/manifest.json') == self.raw, 'Wrong stage owner')
        need(self.b.regular(self.stage + '/fault-before') == FAULT, 'Fault archive changed')
        need(self.b.regular(self.stage + '/status-before') == STATUS, 'Status archive changed')
        need(json.loads(self.b.regular(self.stage + '/settings-before.json')) == self.preferences(),
             'Settings changed; review before continuing')
        for version in ('candidate', 'rollback'):
            for name in CANDIDATES:
                need(self.b.regular(self.stage + '/' + version + '/' + name) ==
                     (self.kit / version / name).read_bytes(), 'Staged bytes changed')

    def switch(self, version):
        need(version in ('candidate', 'rollback'), 'Unknown version')
        self.inhibited()
        self.staged()
        self.verify()
        for name in CANDIDATES:
            desired = (self.kit / version / name).read_bytes()
            path = self.paths[name]
            if self.b.regular(path) == desired:
                continue
            temp = path + '.handoff-' + sha(desired)[:12] + '.new'
            self.once(temp, desired, 0o700)
            self.b.sync()
            self.inhibited()
            self.staged()
            self.b.replace(temp, path)
            self.b.sync()
        self.verify(version)
        self.inhibited()
        self.staged()

    def activate(self):
        self.inhibited()
        self.staged()
        self.verify('candidate')
        # The real session backend must execute/log these checks; the host
        # rehearsal discloses its modeled results. No boolean CLI can skip them.
        self.b.verify_candidate_runtime(CANDIDATES)
        self.b.verify_empty_pool()
        self.inhibited()
        self.verify('candidate')
        self.staged()
        archived = self.stage + '/disabled-cleared'
        need(not self.b.exists(archived), 'Activation already attempted; inspect outcome')
        self.b.sync()
        self.b.replace(ROOT + '/disabled', archived)
        self.b.sync()
        need(self.b.regular(archived) == FAULT and not self.b.exists(ROOT + '/disabled'),
             'Unknown activation outcome')
        need(self.b.regular(ROOT + '/enabled') == TOKENS['enabled'], 'Permanent enable changed')
        self.verify('candidate')
        self.staged()
        return dict(candidate_saved=True, restart_performed=False, target_health_after_restart=False)
