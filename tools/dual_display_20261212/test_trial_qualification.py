#!/usr/bin/env python3
"""Manifest admission tests with explicit synthetic qualification receipts."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from trial_qualification import CHECKS, TRIAL_PHASES, require_execution_ready


class TrialQualification(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.manifest = dict(installation_ready=False, stationary_trial_ready=True,
                             v2={'worker': 'a'*64}, helper={'name': 'helper', 'sha256': 'b'*64})
        self.menu = {'menu': 'c'*64}
        self.receipt = dict(schema=1, scope='offline-stationary-trial', checks=dict.fromkeys(CHECKS, True),
                            runtime={'worker': 'a'*64, 'helper': 'b'*64}, menu=self.menu,
                            physical_transport_verified=False, permanent_install_qualified=False,
                            evidence={str(i)+'.json': 'd'*64 for i in range(12)})
        self.write()
    def write(self):
        data = json.dumps(self.receipt).encode()
        (self.path/'stationary-qualification.json').write_bytes(data)
        self.manifest['stationary_qualification_sha256'] = hashlib.sha256(data).hexdigest()
    def check(self, phase='activate-trial'):
        return require_execution_ready(self.path, self.manifest, self.menu, phase)
    def test_trial_phases_and_permanent_refusal(self):
        for phase in TRIAL_PHASES: self.assertEqual(self.check(phase), 'bounded-stationary-trial-only')
        with self.assertRaisesRegex(ValueError, 'permanent activation'): self.check('activate')
    def test_unqualified_receipt_never_enables(self):
        for key in CHECKS:
            with self.subTest(key=key):
                self.receipt['checks'][key] = False; self.write()
                with self.assertRaisesRegex(ValueError, 'Incomplete'): self.check()
                self.receipt['checks'][key] = True
    def test_missing_changed_or_symlink_receipt(self):
        p = self.path/'stationary-qualification.json'; p.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed'): self.check()
        p.unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'): self.check()
        self.write(); p.rename(self.path/'real.json'); p.symlink_to(self.path/'real.json')
        with self.assertRaisesRegex(ValueError, 'regular'): self.check()
    def test_wrong_components_or_unsupported_claims(self):
        base = copy.deepcopy(self.receipt)
        changes = [('runtime', {}), ('menu', {}), ('physical_transport_verified', True),
                   ('permanent_install_qualified', True), ('evidence', {}), ('scope', 'physical')]
        for key, value in changes:
            with self.subTest(key=key):
                self.receipt = copy.deepcopy(base); self.receipt[key] = value; self.write()
                with self.assertRaises(ValueError): self.check()
    def test_no_trial_flag(self):
        self.manifest.pop('stationary_trial_ready')
        for phase in TRIAL_PHASES | {'activate'}:
            with self.assertRaisesRegex(ValueError, 'incomplete'): self.check(phase)


if __name__ == '__main__': unittest.main()
