#!/usr/bin/env python3
"""Bounded, read-only restart evidence through an existing verified SSH master.

Default is offline. HUD journals are collected first, before crash inventory.
No process/device controls, upload, deletion, access enablement or restart.
"""
import argparse
import datetime
import hashlib
import json
import math
import shlex
import shutil
import subprocess
import time
from pathlib import Path, PurePosixPath
import collect_hud_stability_logs as hud

BASELINE = 'rpm-display-20261211'
ROOTS = ('/fs/sda1/dump', '/var/dump', '/var/opt/sys/persistence/early', '/var/opt/sys/persistence/normal')
COUNTER = '/var/opt/sys/core.counter'
BLOCK = 65536


def digest(b):
    return hashlib.sha256(b).hexdigest()


def listing(path, directory=False):
    p = shlex.quote(path)
    flag = '-d' if directory else '-f'
    command = 'ls -lan ' if directory else 'ls -ldn '
    return ('if [ ! -e ' + p + ' ] && [ ! -L ' + p + ' ]; then exit 3; fi; '
            '[ ' + flag + ' ' + p + ' ] && [ ! -L ' + p + ' ] || exit 4; ' + command + p)


def bounded_read(path, count):
    p = shlex.quote(path)
    return ('[ -f ' + p + ' ] && [ ! -L ' + p + ' ] || exit 4; '
            'dd if=' + p + ' bs=65536 count=' + str(count))


def parse_listing(data):
    result = []
    for line in data.decode('utf-8', errors='strict').splitlines():
        if not line or line.startswith('total '):
            continue
        parts = line.split(None, 8)
        if len(parts) != 9 or len(parts[0]) != 10 or parts[0][0] not in '-dlbcps':
            raise ValueError('Unrecognized listing; original retained, no guessed paths')
        kind, name = parts[0][0], parts[8]
        if kind == 'l':
            name = name.split(' -> ', 1)[0]
        if not parts[4].isdigit():
            raise ValueError('Invalid listing size')
        if name not in ('.', '..'):
            result.append(dict(kind=kind, name=name, bytes=int(parts[4]), listing=line))
    return result


def collect_crashes(remote, output, deadline=120, total_bytes=128*1024**2,
                    per_file=32*1024**2, reserve=512*1024**2, max_entries=512):
    if not 1 <= deadline <= 300 or not BLOCK <= per_file <= 512*1024**2 or not per_file <= total_bytes <= 1024**3:
        raise ValueError('Invalid capture bounds')
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    raw = output / 'raw'; raw.mkdir(mode=0o700)
    manifest = dict(schema=1, read_only=True, target_writes=False, records=[], files=[],
                    directories=list(ROOTS), skipped=[], failure=None, complete=False,
                    limits=dict(seconds=deadline, total_bytes=total_bytes, per_file_bytes=per_file,
                                local_free_reserve=reserve, max_entries=max_entries),
                    scope='Finite live-file copies, not an atomic snapshot or complete boot history')
    start = time.monotonic(); used = 0

    def save():
        manifest['elapsed_seconds'] = time.monotonic() - start
        p = output / 'manifest.next'; p.write_text(json.dumps(manifest, indent=2)+'\n')
        p.replace(output / 'manifest.json')

    def run(command, source=None):
        remaining = deadline - (time.monotonic() - start)
        if remaining <= 0:
            raise RuntimeError('Capture deadline reached; remaining inventory retained')
        if shutil.disk_usage(output).free < reserve + per_file:
            raise RuntimeError('Local free-space reserve reached')
        before = time.monotonic_ns(); utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        timed_out = False
        try:
            r = remote.run(command, timeout=min(20, remaining)); stdout, stderr, code = r.stdout, r.stderr, r.returncode
        except subprocess.TimeoutExpired as e:
            stdout, stderr, code, timed_out = e.stdout or b'', e.stderr or b'', None, True
        number = len(manifest['records']) + 1
        names = [f'{number:05d}.stdout', f'{number:05d}.stderr']
        for name, data in zip(names, (stdout, stderr)):
            (raw / name).write_bytes(data)
            assert digest((raw / name).read_bytes()) == digest(data)
        item = dict(sequence=number, command=command, source_path=source, utc_before=utc,
                    monotonic_before_ns=before, monotonic_after_ns=time.monotonic_ns(),
                    returncode=code, timed_out=timed_out, stdout=names[0], stderr=names[1],
                    bytes=len(stdout), sha256=digest(stdout), stderr_sha256=digest(stderr))
        manifest['records'].append(item); save()
        if timed_out or code == 255:
            raise RuntimeError('Timeout or SSH loss; partial original bytes retained')
        return code, stdout, item

    def copy_file(path):
        nonlocal used
        code, before, meta = run(listing(path), path)
        item = dict(path=path, status='unavailable', metadata_before=meta['stdout'])
        manifest['files'].append(item)
        if code in (3, 4):
            item['status'] = 'missing' if code == 3 else 'not_regular_or_symlink'; save(); return
        if code:
            raise RuntimeError('Metadata read failed: '+path)
        listing_rows = parse_listing(before)
        if len(listing_rows) != 1 or listing_rows[0]['kind'] != '-' or listing_rows[0]['name'] != path:
            raise ValueError('Unexpected file metadata: '+path)
        size = listing_rows[0]['bytes']; item['listed_bytes'] = size
        budget = min(per_file, total_bytes-used)
        if budget < BLOCK:
            item['status'] = 'budget_skipped'; save(); return
        # One block beyond the listed length detects growth; a hard count caps
        # every transfer, even if the target file keeps growing.
        count = min(budget//BLOCK, max(1, math.ceil((size+1)/BLOCK)))
        code, data, record = run(bounded_read(path, count), path)
        used += len(data); item.update(raw=record['stdout'], bytes=len(data), sha256=record['sha256'])
        if code:
            item['status'] = 'read_failed'; save(); return
        code, after, record = run(listing(path), path)
        item['metadata_after'] = record['stdout']
        if code or after != before or len(data) != size:
            item['status'] = 'changed_or_partial'
        else:
            item['status'] = 'copied'
        save()

    try:
        code, identity, _ = run('uname -a')
        if code or b'QNX hu-omap 6.5.0' not in identity:
            raise RuntimeError('Unexpected target identity')
        for cmd in ('date; pidin info', 'pidin ar', 'df -k /tmp /fs/sda1', 'sloginfo'):
            code, _, _ = run(cmd)
            if code:manifest['skipped'].append(dict(command=cmd, reason='command unavailable', returncode=code))
        copy_file(COUNTER)
        queue = [(root, 0) for root in ROOTS]; candidates = []; entries = 0
        while queue:
            path, depth = queue.pop(0)
            code, data, _ = run(listing(path, True), path)
            if code in (3,4):
                manifest['skipped'].append(dict(path=path, reason='missing or symlink/non-directory')); continue
            if code:raise RuntimeError('Directory inventory failed: '+path)
            for entry in parse_listing(data):
                entries += 1
                if entries > max_entries:raise RuntimeError('Inventory entry bound reached')
                name = entry['name']
                if '/' in name or name in ('.','..') or any(ord(c)<32 for c in name):
                    raise ValueError('Unexpected filename; no inferred paths')
                child = str(PurePosixPath(path)/name)
                if entry['kind'] == 'd' and depth < 3:queue.append((child,depth+1))
                elif entry['kind'] == '-':candidates.append((entry['bytes'],child))
                else:manifest['skipped'].append(dict(path=child,reason='special/symlink or depth bound'))
        # Small restart/error records first; bounded core copies follow.
        manifest['planned_files'] = [path for _,path in sorted(candidates)]
        for _,path in sorted(candidates):copy_file(path)
        manifest['total_file_bytes'] = used
        manifest['complete'] = all(x['status'] in ('copied','missing','not_regular_or_symlink') for x in manifest['files']) and not any(x.get('reason') in ('command unavailable','special/symlink or depth bound') for x in manifest['skipped'])
    except (Exception, KeyboardInterrupt) as e:
        manifest['failure'] = str(e) or 'Interrupted; original bytes retained'
    finally:
        save()
    return manifest


def collect_session(remote_factory, output, **limits):
    output.mkdir(parents=True,exist_ok=False,mode=0o700)
    remote = None
    def connection():
        nonlocal remote
        if remote is None:remote=remote_factory()
        return remote
    first = hud.collect(connection, output/'hud', baseline=BASELINE)
    second = collect_crashes(connection(), output/'restart', **limits) if first['collection_finished'] else None
    receipt = dict(schema=1, hud_first=True, target_writes=False, restart=False,
                   hud_collection_finished=first['collection_finished'], installed_identity_matches=first['identity_matches'],
                   restart_collection_finished=bool(second and second['complete']),
                   missing_restart_collection=second is None, no_installation_performed=True)
    (output/'session.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--execute',action='store_true')
    p.add_argument('--ssh-socket',type=Path);p.add_argument('--head');p.add_argument('--output',type=Path)
    p.add_argument('--crash-deadline',type=int,default=120);p.add_argument('--per-file-mib',type=int,default=32);p.add_argument('--total-mib',type=int,default=128)
    a=p.parse_args()
    if not a.execute:
        print(json.dumps(dict(offline=True, baseline=BASELINE, order=['HUD journals and identities','system context','core counter','bounded regular crash/restart files'], roots=ROOTS, limits=dict(seconds=a.crash_deadline,per_file_mib=a.per_file_mib,total_mib=a.total_mib), forbidden=['device reads','service restarts','target writes','fault clearing'], commands=['uname -a','date; pidin info','pidin ar','df -k /tmp /fs/sda1','sloginfo','ls -lan / ls -ldn','bounded dd'], scope='Missing/partial files remain explicit; no installation follows automatically'),indent=2));return
    if not (a.ssh_socket and a.head and a.output):p.error('Existing verified SSH master, head and new output required')
    from run_v1_validation import Remote
    result=collect_session(lambda:Remote(a.ssh_socket,a.head),a.output,deadline=a.crash_deadline,per_file=a.per_file_mib*1024**2,total_bytes=a.total_mib*1024**2)
    print(json.dumps(result))
    if not result['hud_collection_finished'] or not result['restart_collection_finished']:raise SystemExit(1)
if __name__=='__main__':main()
