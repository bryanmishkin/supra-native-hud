#!/usr/bin/env python3
"""Logs-first read-only collection through an existing verified SSH master.

Offline inventory unless --execute is explicit. No access enablement, upload,
diagnostic request, process control, fault clearing or target file modification.
Reuses the 9 December incident collection command set and current hash contract.
"""
import argparse
import datetime
import hashlib
import json
import shlex
import subprocess
import time
from pathlib import Path

from verify_installed_v241_handoff_baseline import contract, REVISION
from v24_menu_upgrade import CANDIDATE, DEST

ROOT = '/var/opt/supra-hud/v1'
STATE = '/tmp/supra-hud-v1'
PREFERENCES = ('dashboard-mode', 'shift-mode', 'shift-rpm', 'shift-light-enabled',
               'dashboard-style', 'tach-color', 'display-profile-v21', 'minimal-display')


def identity_contract(baseline):
    if baseline == REVISION:
        hashes, paths = contract()
        return hashes, paths, CANDIDATE
    if baseline == 'my-vehicle-20261210':
        from verify_installed_minimal_baseline import contract as installed
        from minimal_menu_upgrade import CANDIDATE as menu
        hashes, paths = installed()
        return hashes, paths, menu
    if baseline == 'rpm-display-20261211':
        from frame_stability_upgrade_contract import installed_contract as installed
        from organized_menu_upgrade import CANDIDATE as menu
        hashes, paths = installed()
        return hashes, paths, menu
    raise ValueError('Unknown pinned collection baseline')


def read_command(path):
    p = shlex.quote(path)
    return ('if [ ! -e ' + p + ' ] && [ ! -L ' + p + ' ]; then exit 3; fi; '
            '[ -f ' + p + ' ] && [ ! -L ' + p + ' ] || exit 4; cat ' + p)


def plan(baseline=REVISION):
    hashes, paths, menu = identity_contract(baseline)
    rows = []

    def command(group, cmd):
        rows.append(dict(group=group, command=cmd, source_path=None))

    def files(group, root, names):
        for name in names:
            path = root + '/' + name
            rows.append(dict(group=group, command=read_command(path), source_path=path))

    command('identity', 'uname -a')
    command('clock-before', 'date; pidin info')
    files('critical', ROOT, ('last-resident.status', 'disabled', 'enabled', 'armed',
          'consumed', 'fault-first.json', *('fault-recent-%d.json' % i for i in range(4)),
          'last-gate-hmi.status', 'last-gate-nav.status'))
    files('critical', STATE, ('resident.status', 'resident.stderr', 'worker.result',
          'worker.stderr', 'last-result', 'acceptance.json', 'admission.json', 'heartbeat',
          'worker.starts', 'hook.log', 'coverage-failure.json', 'failed-factory-observed.bin',
          'failed-factory-presend.bin', 'failed-factory-request.bin', 'failed-factory-reply.bin'))
    command('processes-before', 'pidin ar')
    files('volatile', STATE, ('active.jsonl', 'previous.jsonl', 'active.jsonl.pressure.jsonl',
          'previous.jsonl.pressure.jsonl', 'startup.pcap'))
    files('persistent', ROOT, ('boost-errors.jsonl', 'boost-errors.jsonl.previous', *PREFERENCES))
    files('trips', ROOT + '/trips-v22', ('index',))
    for i in range(16):
        files('trips', ROOT + '/trips-v22', tuple('trip-%d%s' % (i, suffix)
              for suffix in ('.start.json', '.previous.jsonl', '.jsonl', '.critical.previous.jsonl', '.critical.jsonl')))
    for cmd in ('ls -lan ' + ROOT + ' ' + ROOT + '/trips-v22 ' + STATE,
                'ifconfig -a', 'netstat -rn', 'netstat -an', 'df -k ' + ROOT + ' /tmp',
                'df -g /fs/sda0'):
        command('context', cmd)
    for name, expected in hashes.items():
        rows.append(dict(group='installed-identity', command=read_command(paths[name]),
                         source_path=paths[name], expected_sha256=expected))
    for name, expected in menu.items():
        path = DEST + '/' + name
        rows.append(dict(group='menu-identity', command=read_command(path),
                         source_path=path, expected_sha256=expected))
    # A second passive snapshot exposes progression/rotation, not visual health.
    files('state-after', STATE, ('acceptance.json', 'admission.json', 'heartbeat',
          'worker.starts', 'active.jsonl', 'worker.result', 'resident.status'))
    files('tokens-after', ROOT, ('enabled', 'disabled', 'armed', *PREFERENCES))
    command('clock-after', 'date; pidin info')
    command('processes-after', 'pidin ar')
    command('inventory-after', 'ls -lan ' + ROOT + ' ' + ROOT + '/trips-v22 ' + STATE)
    return rows


def digest(data):
    return hashlib.sha256(data).hexdigest()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def collect(remote_factory, output, command_timeout=20, deadline_seconds=120, baseline=REVISION):
    if not 1 <= command_timeout <= 50 or not 1 <= deadline_seconds <= 300:
        raise ValueError('Invalid bounded collection timeouts')
    requests = plan(baseline)
    # Refuse existing evidence before opening even the verified session.
    output.mkdir(parents=True, mode=0o700, exist_ok=False)
    raw = output / 'raw'
    raw.mkdir(mode=0o700)
    (output / 'plan.json').write_text(json.dumps(requests, indent=2) + '\n')
    rows, failure = [], None
    started = time.monotonic()
    try:
        remote = remote_factory()
        for item in requests:
            remaining = deadline_seconds - (time.monotonic() - started)
            if remaining <= 0:
                raise RuntimeError('Collection deadline reached; partial evidence retained')
            before, mono = utc(), time.monotonic_ns()
            timeout = False
            try:
                r = remote.run(item['command'], timeout=min(command_timeout, remaining))
                stdout, stderr, rc = r.stdout, r.stderr, r.returncode
            except subprocess.TimeoutExpired as e:
                stdout, stderr, rc, timeout = e.stdout or b'', e.stderr or b'', None, True
            index = len(rows) + 1
            outname, errname = '%05d.stdout' % index, '%05d.stderr' % index
            (raw / outname).write_bytes(stdout)
            (raw / errname).write_bytes(stderr)
            row = dict(item, sequence=index, utc_before=before, utc_after=utc(),
                       monotonic_before_ns=mono, monotonic_after_ns=time.monotonic_ns(),
                       returncode=rc, timed_out=timeout, stdout=outname, stderr=errname,
                       bytes=len(stdout), sha256=digest(stdout), stderr_sha256=digest(stderr),
                       read_status=('partial_timeout' if timeout else 'ok' if rc == 0 else
                                    'missing' if item['source_path'] and rc == 3 else
                                    'not_regular_or_symlink' if item['source_path'] and rc == 4 else 'failed'))
            if 'expected_sha256' in item:
                row['identity_matches'] = rc == 0 and row['sha256'] == item['expected_sha256']
            rows.append(row)
            with (raw / 'commands.jsonl').open('a') as f:
                f.write(json.dumps(row) + '\n')
            if timeout or rc == 255:
                raise RuntimeError('Read timeout or SSH transport loss; partial evidence retained')
            if item['group'] == 'identity' and (rc or b'QNX hu-omap 6.5.0' not in stdout):
                raise RuntimeError('Unexpected target identity; collection stopped')
    except KeyboardInterrupt:
        failure = 'Collection interrupted; partial evidence retained'
    except Exception as e:
        failure = str(e)
    finally:
        checked = [r for r in rows if 'identity_matches' in r]
        expected_count = sum('expected_sha256' in r for r in requests)
        manifest = dict(format='supra-stability-logs-1', baseline_revision=baseline,
            read_only=True, target_writes=False, restart=False, diagnostic_requests=False,
            collection_finished=failure is None and len(rows) == len(requests), failure=failure,
            planned_records=len(requests), files=rows, remaining_records=requests[len(rows):],
            total_stdout_bytes=sum(r['bytes'] for r in rows),
            all_expected_identities_read=len(checked) == expected_count,
            identity_matches=(all(r['identity_matches'] for r in checked)
                              if len(checked) == expected_count else None),
            incomplete_or_unavailable_reads=sum(r['read_status'] != 'ok' for r in rows),
            elapsed_seconds=time.monotonic() - started,
            scope='Original live-file bytes, not an atomic snapshot. File rotation, missing files, failed reads and partial trailing records remain explicit. No healthy-worker prerequisite. Finite retained logs do not guarantee every drive or event.')
        (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        for row in rows:
            assert digest((raw / row['stdout']).read_bytes()) == row['sha256']
            assert digest((raw / row['stderr']).read_bytes()) == row['stderr_sha256']
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute', action='store_true')
    p.add_argument('--ssh-socket', type=Path)
    p.add_argument('--head')
    p.add_argument('--output', type=Path)
    p.add_argument('--baseline', choices=(REVISION, 'my-vehicle-20261210', 'rpm-display-20261211'), default=REVISION)
    a = p.parse_args()
    if not a.execute:
        print(json.dumps(dict(offline=True, target_writes=False, baseline_revision=a.baseline,
                              command_timeout_seconds=20, total_deadline_seconds=120, records=plan(a.baseline)), indent=2))
        return
    if not (a.ssh_socket and a.head and a.output):
        p.error('Execution requires existing --ssh-socket, --head and a fresh --output')
    from run_v1_validation import Remote
    m = collect(lambda: Remote(a.ssh_socket, a.head), a.output, baseline=a.baseline)
    print(json.dumps({k: m[k] for k in ('collection_finished', 'failure', 'total_stdout_bytes',
          'identity_matches', 'incomplete_or_unavailable_reads', 'elapsed_seconds')}))
    if not m['collection_finished']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
