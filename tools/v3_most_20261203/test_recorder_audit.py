"""Static target-audit controls using retained inputs; no target execution."""
import copy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import audit_recorder as audit

ROOT=Path(__file__).resolve().parents[4]


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary=Path(os.environ.get('SOCKETIPC_QNX_RECORDER',ROOT/'outputs/v3-socketipc-qnx-build-2026-12-03/attempt-03/target/passive_socketipc-qnx'))
        cls.runtime=ROOT/'outputs/car-session-consolidated-2026-11-16/bundle/files'
        cls.baseline=ROOT/'outputs/supra-passive-capture-kit/supra-passive-capture-qnx'
        assert cls.binary.is_file(), 'Build the separate QNX recorder first'

    def test_actual_retained_inputs(self):
        result=audit.run(self.binary,self.runtime,self.baseline)
        self.assertTrue(result['static_checks_passed'])
        self.assertEqual(result['unresolved_strong'],[])

    def test_version_mismatch_is_not_hidden_by_symbol_names(self):
        original=audit.details
        def altered(path):
            row=original(path)
            if row['soname']=='libsocket.so.3':
                row=copy.deepcopy(row)
                for item in row['versioned_exports']:
                    if item['version']=='libsocket.so.2':item['version']='unavailable-test-version'
            return row
        with patch.object(audit,'details',altered):
            result=audit.run(self.binary,self.runtime,self.baseline)
        self.assertFalse(result['static_checks_passed'])
        self.assertEqual(len(result['unresolved_strong']),8)

    def test_missing_libraries_are_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            result=audit.run(self.binary,Path(td),self.baseline)
        self.assertFalse(result['static_checks_passed'])
        self.assertEqual(set(result['missing_libraries']),{'libc.so.3','libsocket.so.3'})

    def test_runtime_abi_mismatch_is_rejected(self):
        original=audit.details
        def altered(path):
            row=original(path)
            if row['soname']=='libc.so.3':row['elf_flags']='0x0'
            return row
        with patch.object(audit,'details',altered):
            result=audit.run(self.binary,self.runtime,self.baseline)
        self.assertFalse(result['static_checks_passed'])
        self.assertFalse(next(r['matches'] for r in result['library_abi_checks'] if r['library']=='libc.so.3'))


if __name__=='__main__':unittest.main()
