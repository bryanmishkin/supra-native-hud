#!/usr/bin/env python3
"""Exact private candidate/rollback bytes on host filesystems; no car access.

Process absence, receiver ownership and QNX execution gates are modeled here,
explicitly. File writes, readback, rename, permissions and interruptions are real.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from handoff_repair_transaction import HandoffRepair, CANDIDATES, FAULT, STATUS, ROOT, MENU, DEST, TOKENS, PREFERENCES
from verify_installed_v241_baseline import contract

class Disk:
    def __init__(self, directory, fail=None, after=False):
        self.directory = directory
        self.fail, self.after, self.count = fail, after, 0
        self.stopped = self.runtime = self.empty = True
        self.partial = False
    def path(self, path):
        return self.directory / path.lstrip('/')
    def exists(self, path):
        return self.path(path).exists() or self.path(path).is_symlink()
    def regular(self, path):
        p = self.path(path)
        if p.is_symlink() or not p.is_file():
            raise ValueError('Not a regular file')
        return p.read_bytes()
    def verify_private_directory(self, path):
        p = self.path(path)
        if p.is_symlink() or not p.is_dir() or p.stat().st_mode & 0o022:
            raise ValueError('Untrusted directory')
    def action(self, action):
        self.count += 1
        if self.count == self.fail and not self.after:
            raise OSError('interrupted before operation')
        action()
        if self.count == self.fail and self.after:
            raise OSError('interrupted after operation')
    def mkdir(self, path):
        self.action(lambda: self.path(path).mkdir(mode=0o700))
    def put(self, path, body, mode):
        def write():
            with self.path(path).open('xb') as f:
                f.write(body[:max(1, len(body)//2)] if self.partial else body)
                f.flush()
                os.fsync(f.fileno())
            os.chmod(self.path(path), mode)
            if self.partial:
                raise OSError('partial write')
        self.action(write)
    def replace(self, source, target):
        self.action(lambda: self.path(source).replace(self.path(target)))
    def sync(self):
        self.action(lambda: None)  # Host file writes fsync; not a QNX power-cut test.
    def verify_stopped(self):
        if not self.stopped:
            raise ValueError('Modeled HUD still running')
    def verify_candidate_runtime(self, hashes):
        assert hashes == CANDIDATES
        if not self.runtime:
            raise ValueError('Modeled target runtime failure')
    def verify_empty_pool(self):
        if not self.empty:
            raise ValueError('Modeled unproven ownership')

def setup(directory, baseline, menu, fail=None, after=False):
    b = Disk(directory, fail, after)
    hashes, paths = contract()
    for name, digest in hashes.items():
        data = (baseline / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest
        p = b.path(paths[name]);p.parent.mkdir(parents=True, exist_ok=True, mode=0o700);p.write_bytes(data)
    for name, digest in MENU.items():
        data = (menu / name).read_bytes();assert hashlib.sha256(data).hexdigest() == digest
        p = b.path(DEST + '/' + name);p.parent.mkdir(parents=True, exist_ok=True, mode=0o700);p.write_bytes(data)
    for name, value in {'disabled':FAULT, 'last-resident.status':STATUS, 'enabled':TOKENS['enabled'],
                        'dashboard-mode':b'on\n', 'shift-mode':b'flash\n', 'shift-rpm':b'6700\n',
                        'tach-color':b'5\n', 'display-profile-v21':b'fixture-owner-saved-settings\n'}.items():
        b.path(ROOT + '/' + name).write_bytes(value)
    return b

def expect_failure(function):
    try:
        function()
    except (ValueError, OSError):
        return
    raise AssertionError('Expected refusal')

def invariant(b, repair, original_preferences):
    assert b.regular(ROOT + '/enabled') == TOKENS['enabled']
    assert repair.preferences() == original_preferences
    repair.verify()
    if b.exists(ROOT + '/disabled'):
        assert b.regular(ROOT + '/disabled') == FAULT
    else:
        repair.verify('candidate')
        assert b.regular(repair.stage + '/disabled-cleared') == FAULT

def run(args):
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        b=setup(Path(tmp), args.baseline, args.menu);r=HandoffRepair(b,args.kit);prefs=r.preferences()
        r.stage_files();r.switch('candidate');r.activate();operations=b.count
        invariant(b,r,prefs)
        results.append(dict(case='complete', passed=True, operations=operations))
    for after in (False, True):
        for fail in range(1,operations+1):
            with tempfile.TemporaryDirectory() as tmp:
                b=setup(Path(tmp),args.baseline,args.menu,fail,after);r=HandoffRepair(b,args.kit);prefs=r.preferences()
                expect_failure(lambda:(r.stage_files(),r.switch('candidate'),r.activate()))
                invariant(b,r,prefs)
                results.append(dict(case='interruption', operation=fail, after=after, passed=True))
    for case in ('different-fault','unknown-component','changed-setting','lost-enable','running',
                 'runtime-failure','ownership-unknown','partial-stage','rollback','stale-stage-symlink'):
        with tempfile.TemporaryDirectory() as tmp:
            b=setup(Path(tmp),args.baseline,args.menu);r=HandoffRepair(b,args.kit)
            if case=='partial-stage':
                b.partial=True;expect_failure(r.stage_files);b.partial=False;expect_failure(r.stage_files)
            elif case=='stale-stage-symlink':
                outside=Path(tmp)/'outside';outside.mkdir(mode=0o700);b.path(r.stage).symlink_to(outside,target_is_directory=True)
                expect_failure(r.stage_files);assert list(outside.iterdir())==[]
            else:
                r.stage_files()
                if case=='different-fault':b.path(ROOT+'/disabled').write_bytes(b'unrelated fault\n')
                elif case=='unknown-component':b.path(r.paths['supra-resident-qnx']).write_bytes(b'unknown')
                elif case=='changed-setting':b.path(ROOT+'/shift-rpm').write_bytes(b'6800\n')
                elif case=='lost-enable':b.path(ROOT+'/enabled').unlink()
                elif case=='running':b.stopped=False
                if case in ('different-fault','unknown-component','changed-setting','lost-enable','running'):
                    before=b.count;expect_failure(lambda:r.switch('candidate'));assert b.count==before
                else:
                    r.switch('candidate')
                    if case=='rollback':r.switch('rollback');r.verify('rollback')
                    else:
                        b.runtime=case!='runtime-failure';b.empty=case!='ownership-unknown'
                        expect_failure(r.activate)
            assert b.exists(ROOT+'/disabled')
            results.append(dict(case=case,passed=True))
    args.output.write_text(json.dumps(dict(cases=results,passed=len(results),
        actual_candidate_bytes=True,actual_filesystem=True,
        candidate_sha256=CANDIDATES,
        transaction_source_sha256=hashlib.sha256((Path(__file__).resolve().parents[1]/'tools/handoff_repair_transaction.py').read_bytes()).hexdigest(),
        target_process_runtime_and_pool_gates='modeled; not target qualification'),indent=2)+'\n')
    print(json.dumps(dict(passed=len(results),mutating_operations=operations)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('kit','baseline','menu','output'):p.add_argument('--'+name,type=Path,required=True)
    run(p.parse_args())
