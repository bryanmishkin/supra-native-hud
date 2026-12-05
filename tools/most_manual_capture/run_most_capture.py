#!/usr/bin/env python3
"""One bounded manual MOST recording through an existing verified SSH master.

Default is an offline plan. No startup changes, receiver commands, service
signals, firmware writes or automatic retries. Only a unique /tmp directory is
written. A timeout leaves remote state unknown and prevents cleanup.
"""
import argparse
import hashlib
import json
import re
import shlex
import subprocess
import time
import uuid
from pathlib import Path

from run_v1_validation import Remote
from inspect_most_capture import inspect_capture

KIT = Path(__file__).resolve().parent
BINARY = KIT / 'target/passive_socketipc-qnx'
BINARY_SHA = 'f4aa7996d84cd28806b75ecc2d12be40eb8f6363dcf2d04143211e1272d8c576'
ORIGINAL_BINARY_SHA = BINARY_SHA
TIMED_SOURCE_SHA = '134e3ec3b8a70602a3661174d8c82c300d6aa4ea422f32252bbb594c02e66612'
SDK_IMAGE_ID = 'sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb'
SECONDS = 15
BYTE_LIMIT = 524288
RESERVE = 8388608
PACKET_LIMIT = 2048
HEADROOM = 262144
STATE_ROOT = '/tmp/supra-hud-v1'
INSTALLED_MANIFEST_SHA = '2d9812d9e21e9a5f987481ce566b9ada19c02343df791eb8e79a9b48d5af7d2b'
INSTALLED_PAIR = {
    'supra-resident-qnx': 'c7f671c403f5ad54a6005a581ed8d70ad7f1382645b852d926c783c30f340d08',
    'supra-standalone-parked-qnx': '7001ed540800c980cdb5d404d69106909fc8c92bd17f94ae6f0fa8313f34663f',
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def q(value):
    return shlex.quote(str(value))


def save(path, value):
    temp = path.with_suffix(path.suffix + '.new')
    temp.write_text(json.dumps(value, indent=2) + '\n')
    temp.replace(path)


def load_prepared_recorder():
    """Require the corrected local build before any connection or target action."""
    global BINARY, BINARY_SHA
    path = KIT / 'prepared/manifest.json'
    need(path.is_file(), 'Corrected QNX build is required. Run build_timed_recorder.py in the existing Mac QNX build environment first; the original ELF is reference-only.')
    manifest = json.loads(path.read_text())
    expected = {'format': 'supra-most-timed-recorder-v1', 'binary': 'passive_socketipc-timed-qnx',
                'source_sha256': TIMED_SOURCE_SHA, 'original_binary_sha256': ORIGINAL_BINARY_SHA,
                'image_id': SDK_IMAGE_ID, 'abi_checks_passed': True}
    need(all(manifest.get(k) == v for k, v in expected.items()), 'Prepared-recorder provenance or ABI checks differ.')
    need(sha((KIT / 'source/passive_socketipc-timed.c').read_bytes()) == TIMED_SOURCE_SHA, 'Corrected source changed.')
    candidate = path.parent / manifest['binary']
    digest = sha(candidate.read_bytes())
    need(digest == manifest.get('binary_sha256') and digest != ORIGINAL_BINARY_SHA,
         'Corrected binary digest differs or the original ELF was substituted.')
    BINARY, BINARY_SHA = candidate, digest
    return manifest


def load_installed_identity(path):
    """Exact repaired V2.1 manifest; older V2/V2.1 kits fail before SSH."""
    raw = path.read_bytes()
    need(sha(raw) == INSTALLED_MANIFEST_SHA, 'Expected the exact repaired V2.1 manifest; refuse other kits.')
    manifest = json.loads(raw)
    need(manifest.get('format') == 'supra-v21-upgrade-1'
         and manifest.get('candidate_version') == '2.1'
         and manifest.get('v2') == INSTALLED_PAIR, 'Installed V2.1 contract differs.')
    hashes = dict(manifest['v1'], **manifest['v2'])
    paths = manifest['paths']
    need(len(hashes) == 15 and set(paths) == set(hashes)
         and len(set(paths.values())) == 15, 'Installed identity inventory differs.')
    return {paths[name]: digest for name, digest in hashes.items()}


def run_command(token, argv):
    need(re.fullmatch('[0-9a-f]{32}', token) is not None, 'Invalid session token.')
    # echo is observed working on this head unit. All operands are fixed text,
    # lowercase hex or the shell PID: no option/backslash interpretation.
    return 'echo SUPRA_MOST_RUN ' + token + ' "$$" || exit 125\nexec ' + ' '.join(q(a) for a in argv)


def completion_receipt(result, row, prefix, token):
    match = re.fullmatch(rb'SUPRA_MOST_RUN ' + token.encode() + rb' ([1-9][0-9]*)\r?\n', result.stdout)
    return {'observed_returncode': result.returncode, 'timed_out': False,
            'completion_observed': result.returncode >= 0 and result.returncode != 255 and match is not None,
            'run_marker_verified': match is not None, 'observed_exec_pid': int(match[1]) if match else None,
            'final_stderr': result.stderr.decode('utf-8', 'replace'), 'journal': prefix.name,
            'host_elapsed_seconds': row['elapsed_seconds']}


def present_regular(journal, path):
    # Exit status is the witness; SSH/permission failures cannot become absence.
    command = ('if [ -L ' + q(path) + ' ]; then exit 41; '
               'elif [ -f ' + q(path) + ' ]; then exit 0; '
               'elif [ -e ' + q(path) + ' ]; then exit 41; else exit 40; fi')
    result, _, _ = journal.run(command)
    need(result.returncode in (0, 40), 'File type or existence could not be established; retain evidence.')
    return result.returncode == 0


def retain_original(path, data):
    try:
        with path.open('xb') as f:
            f.write(data)
    except FileExistsError:
        if path.read_bytes() != data:
            alternate = path.with_name(path.name + '.changed-' + uuid.uuid4().hex)
            with alternate.open('xb') as f:
                f.write(data)
            raise ValueError('Retrieved evidence changed; original and changed bytes retained, cleanup refused.')


class Journal:
    def __init__(self, remote, output):
        self.remote, self.output = remote, output
        self.index = len(list(output.glob('command-*.json')))

    def run(self, command, data=None, timeout=15):
        self.index += 1
        prefix = self.output / ('command-%04d' % self.index)
        row = {'command': command, 'timeout_seconds': timeout,
               'input_bytes': len(data) if data is not None else None,
               'input_sha256': sha(data) if data is not None else None,
               'started_utc_epoch': time.time(), 'timed_out': False}
        start = time.monotonic()
        try:
            result = self.remote.run(command, data, timeout=timeout)
            stdout, stderr = result.stdout, result.stderr
            row['returncode'] = result.returncode
        except subprocess.TimeoutExpired as error:
            stdout, stderr = error.stdout or b'', error.stderr or b''
            row['returncode'], row['timed_out'] = None, True
            result = None
        row['elapsed_seconds'] = time.monotonic() - start
        prefix.with_suffix('.stdout').write_bytes(stdout)
        prefix.with_suffix('.stderr').write_bytes(stderr)
        save(prefix.with_suffix('.json'), row)
        if result is None:
            raise TimeoutError('SSH command timed out; remote completion is unknown. Preserve the session; do not retry or clean up.')
        return result, row, prefix

    def checked(self, command, data=None, timeout=15):
        result, _, _ = self.run(command, data, timeout)
        need(result.returncode == 0, 'Target command did not succeed; see saved journal.')
        return result.stdout

    def read(self, path):
        return self.checked('cat ' + q(path))


def free_bytes(journal):
    raw = journal.checked('df -k /fs/ram5').decode('utf-8', 'replace')
    values = []
    for line in raw.splitlines():
        fields = line.split()
        if len(fields) >= 6 and fields[1:4] and all(x.isdigit() for x in fields[1:4]) and fields[-1].rstrip('/') == '/fs/ram5':
            values.append(int(fields[3]) * 1024)
    need(len(values) == 1, 'Cannot establish RAM5 free space from this output.')
    return values[0]


def health_sample(journal):
    acceptance = json.loads(journal.read(STATE_ROOT + '/acceptance.json'))
    need(acceptance.get('worker_running') is True and acceptance.get('available') is True
         and acceptance.get('quarantined') is False, 'Current V2.1 availability/health needs review before a new test.')
    raw = journal.read(STATE_ROOT + '/active.jsonl')
    lines = raw.splitlines()
    if raw and not raw.endswith(b'\n'):
        lines = lines[:-1]
    samples = [row['sample_ms'] for row in (json.loads(line) for line in lines) if 'sample_ms' in row]
    need(bool(samples), 'No complete RPM sample in current worker journal.')
    sample = samples[-1]
    heartbeat = int(journal.read(STATE_ROOT + '/heartbeat'))
    need(type(sample) is int and sample >= 0 and -100 <= heartbeat - sample <= 1500,
         'V2 heartbeat/RPM freshness does not match the existing health contract.')
    return {'acceptance': acceptance, 'sample_ms': sample, 'heartbeat': heartbeat}


def health(journal, identities):
    observed = {path: sha(journal.read(path)) for path in identities}
    need(observed == identities, 'Installed repaired V2.1 identity changed; preserve newer work and review.')
    need(journal.read('/var/opt/supra-hud/v1/enabled') == b'SUPRA-PERSISTENT-1\n', 'Persistent V2 enable marker differs.')
    flags = journal.checked('if [ -e /var/opt/supra-hud/v1/disabled ] || [ -e /var/opt/supra-hud/v1/armed ]; then exit 1; fi')
    first = health_sample(journal)
    time.sleep(1.1)
    last = health_sample(journal)
    need(last['sample_ms'] > first['sample_ms'] and last['heartbeat'] > first['heartbeat'], 'V2 progress did not advance.')
    need(last['acceptance']['worker_starts'] == first['acceptance']['worker_starts']
         and last['acceptance']['uptime_ms'] >= first['acceptance']['uptime_ms'], 'V2 worker/session changed during health check.')
    return {'identities': observed, 'first': first, 'last': last}


def collect(journal, state, output):
    files = {}
    for name in ('capture.claim', 'capture.pcap', 'capture.events.jsonl'):
        remote = state['remote_dir'] + '/' + name
        if not present_regular(journal, remote):
            files[name] = {'present': False}
            continue
        first = journal.read(remote)
        second = journal.read(remote)
        retain_original(output / name, first)
        files[name] = {'present': True, 'stable_across_two_reads': first == second,
                       'bytes': len(first), 'sha256': sha(first)}
        if first != second:
            retain_original(output / (name + '.second-read'), second)
    state['collected_files'] = files
    receipt = dict(state.get('capture_receipt', {}))
    receipt.update(expected_seconds=SECONDS, expected_byte_limit=BYTE_LIMIT,
                   expected_reserve=RESERVE, expected_packet_limit=PACKET_LIMIT,
                   recorder_source_sha256=TIMED_SOURCE_SHA, deadline_policy='ceil_before_claim',
                   files_stable=all(files.get(n, {}).get('stable_across_two_reads') is True
                                    for n in ('capture.pcap', 'capture.events.jsonl')))
    save(output / 'capture-receipt.json', receipt)
    if all(files.get(n, {}).get('present') for n in ('capture.pcap', 'capture.events.jsonl')):
        result = inspect_capture((output / 'capture.pcap').read_bytes(),
                                 (output / 'capture.events.jsonl').read_bytes(), receipt)
    else:
        result = {'recording_complete': False, 'target_traffic_observed': False,
                  'both_directions_observed': False, 'errors': ['Missing PCAP or sidecar.']}
    save(output / 'capture-analysis.json', result)
    state['analysis'] = result
    return result


def load_state(output, head):
    state = json.loads((output / 'session.json').read_text())
    need(state.get('head') == head and state.get('binary_sha256') == BINARY_SHA, 'Session identity differs.')
    need(state.get('installed_manifest_sha256') == INSTALLED_MANIFEST_SHA,
         'Session does not use the repaired V2.1 contract; preserve historical evidence separately.')
    token = state.get('session', '')
    need(bool(re.fullmatch('[0-9a-f]{32}', token)) and state.get('remote_dir') == '/tmp/supra-most-' + token,
         'Invalid owned target directory.')
    return state


def cleanup_owned(journal, state, output):
    receipt = state.get('capture_receipt', {})
    need(receipt.get('completion_observed') is True, 'Capture termination is not established; cleanup refused.')
    need(state.get('post_health') is not None, 'Post-capture V2 health was not recorded.')
    files = state.get('collected_files', {})
    need(bool(files), 'No saved capture-file inventory.')
    remote_dir = state['remote_dir']
    journal.checked('if [ -L ' + q(remote_dir) + ' ] || [ ! -d ' + q(remote_dir) + ' ]; then exit 1; fi')
    need(journal.read(remote_dir + '/owner.txt') == state['session'].encode() + b'\n', 'Ownership marker differs.')
    need(sha(journal.read(remote_dir + '/passive_socketipc-qnx')) == BINARY_SHA, 'Owned binary changed.')
    names = ['owner.txt', 'passive_socketipc-qnx']
    for name in ('capture.claim', 'capture.pcap', 'capture.events.jsonl'):
        item = files.get(name, {})
        if item.get('present'):
            local = output / name
            need(item.get('stable_across_two_reads') is True and local.is_file() and sha(local.read_bytes()) == item['sha256'], 'Local evidence incomplete or changed.')
            need(sha(journal.read(remote_dir + '/' + name)) == item['sha256'], 'Target evidence changed; retain it.')
            names.append(name)
    inventory = journal.checked('ls -a1 ' + q(remote_dir)).decode('utf-8', 'strict').splitlines()
    need(set(inventory) == set(names) | {'.', '..'}, 'Unexpected directory inventory; no files will be removed.')
    for name in names:
        journal.checked('if [ -L ' + q(remote_dir + '/' + name) + ' ]; then exit 1; fi')
    journal.checked('rm ' + ' '.join(q(remote_dir + '/' + name) for name in names))
    empty = journal.checked('ls -a1 ' + q(remote_dir)).decode('utf-8', 'strict').splitlines()
    need(set(empty) == {'.', '..'}, 'Directory is no longer empty; preserve it.')
    # Exact empty, completed experiment only. This command was verified on QNX
    # in the retained 19 November cleanup; no wildcard or unrelated parent.
    journal.checked('if [ -L ' + q(remote_dir) + ' ] || [ ! -d ' + q(remote_dir) + ' ]; then exit 1; fi\nrm -r ' + q(remote_dir))
    journal.checked('if [ -e ' + q(remote_dir) + ' ] || [ -L ' + q(remote_dir) + ' ]; then exit 1; fi')
    state['owned_directory_removed'] = True
    return state


def execute(args):
    identities = load_installed_identity(args.installed_manifest)
    prepared_manifest = load_prepared_recorder()
    need(BINARY.is_file() and sha(BINARY.read_bytes()) == BINARY_SHA, 'Packaged recorder bytes differ.')
    output = args.output.resolve()
    if args.phase == 'run':
        output.mkdir(parents=True, exist_ok=False)
        token = uuid.uuid4().hex
        state = {'session': token, 'head': args.head, 'binary_sha256': BINARY_SHA,
                 'recorder_source_sha256': TIMED_SOURCE_SHA, 'prepared_manifest': prepared_manifest,
                 'installed_manifest_sha256': INSTALLED_MANIFEST_SHA, 'installed_identities': identities,
                 'remote_dir': '/tmp/supra-most-' + token, 'capture_attempted': False,
                 'startup_changes': False, 'factory_process_signals': False}
        save(output / 'session.json', state)
    else:
        state = load_state(output, args.head)
    try:
        journal = Journal(Remote(args.ssh_socket, args.head), output)
        if args.phase == 'collect':
            collect(journal, state, output)
            state['post_health'] = health(journal, identities)
            return state
        if args.phase == 'cleanup':
            return cleanup_owned(journal, state, output)

        system = journal.checked('uname -a')
        need(b'QNX hu-omap 6.5.0' in system and b'armle' in system, 'Unexpected target OS.')
        tmp = journal.checked('ls -ld /tmp').decode('utf-8', 'replace')
        need(tmp.strip().split(' -> ')[-1] == '/fs/ram5', 'Current /tmp mapping differs.')
        journal.checked('mount')
        interface = journal.checked('ifconfig veom0')
        need(b'UP' in interface and b'RUNNING' in interface and b'160.48.199.254' in interface,
             'Expected internal interface is not established.')
        journal.checked('netstat -rn')
        journal.checked('netstat -an')
        state['pre_health'] = health(journal, identities)
        state['free_before_stage'] = free_bytes(journal)
        need(state['free_before_stage'] >= RESERVE + BYTE_LIMIT + HEADROOM + len(BINARY.read_bytes()), 'Insufficient free RAM5 space for the bounded test.')
        remote_dir = state['remote_dir']
        journal.checked('umask 077\nmkdir ' + q(remote_dir))
        state['directory_created'] = True
        save(output / 'session.json', state)
        for name, data in (('owner.txt', state['session'].encode() + b'\n'), ('passive_socketipc-qnx', BINARY.read_bytes())):
            path = remote_dir + '/' + name
            journal.checked('set -C\numask 077\ncat > ' + q(path), data)
            need(journal.read(path) == data, 'Staged bytes did not match readback.')
        binary = remote_dir + '/passive_socketipc-qnx'
        journal.checked('chmod 700 ' + q(binary))
        usage, _, _ = journal.run(q(binary), timeout=10)
        need(usage.returncode == 2 and b'Usage:' in usage.stderr and b'--capture veom0 PREFIX' in usage.stderr,
             'Direct native usage check failed. Preserve evidence; do not remount, invoke another loader or retry.')
        state['direct_tmp_usage_check_passed'] = True
        state['free_after_stage'] = free_bytes(journal)
        need(state['free_after_stage'] >= RESERVE + BYTE_LIMIT + HEADROOM, 'Free space changed after staging.')
        state['capture_attempted'] = True
        state['capture_receipt'] = {'observed_returncode': None, 'timed_out': False,
                                    'completion_observed': False, 'run_marker_verified': False}
        save(output / 'session.json', state)
        argv = [binary, '--capture', 'veom0', remote_dir + '/capture', '--seconds', str(SECONDS),
                '--max-bytes', str(BYTE_LIMIT), '--reserve-bytes', str(RESERVE), '--max-packets', str(PACKET_LIMIT)]
        command = run_command(state['session'], argv)
        try:
            result, row, prefix = journal.run(command, timeout=45)
        except TimeoutError:
            state['capture_receipt']['timed_out'] = True
            state['capture_receipt']['completion_observed'] = False
            raise
        state['capture_receipt'] = completion_receipt(result, row, prefix, state['session'])
        save(output / 'session.json', state)
        need(state['capture_receipt']['completion_observed'], 'Remote completion unknown; preserve evidence and do not retry/clean up.')
        collect(journal, state, output)
        state['post_health'] = health(journal, identities)
        before, after = state['pre_health']['last']['acceptance'], state['post_health']['first']['acceptance']
        state['worker_counters_unchanged_across_test'] = all(before[k] == after[k] for k in ('worker_starts', 'clean_stops'))
        return state
    except Exception as error:
        state['last_error'] = str(error)
        raise
    finally:
        save(output / 'session.json', state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['run', 'collect', 'cleanup'])
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--ssh-socket', type=Path)
    parser.add_argument('--head', default='169.254.199.119')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--installed-manifest', type=Path)
    args = parser.parse_args()
    if not args.execute:
        print(json.dumps({'mode': 'offline_plan', 'phase': args.phase, 'network_access': False,
            'installed_manifest_sha256': INSTALLED_MANIFEST_SHA,
            'corrected_qnx_build_required': True, 'build_command': 'python3 build_timed_recorder.py --build',
            'interface': 'veom0', 'filter': 'host 160.48.199.253 and tcp port 5555',
            'requested_seconds': SECONDS, 'combined_byte_cap': BYTE_LIMIT, 'free_space_reserve': RESERVE,
            'required_additional_headroom': HEADROOM, 'target_packet_limit': PACKET_LIMIT,
            'limits': ['15 seconds is not a universal process-lifetime bound.',
                       'This is a manual current-traffic pilot, not a complete-startup registry capture.',
                       'A lost SSH result leaves remote completion unknown; no automatic retry or cleanup.']}, indent=2))
        return
    if args.ssh_socket is None or args.output is None or args.installed_manifest is None:
        parser.error('--ssh-socket, --output and --installed-manifest are required with --execute')
    result = execute(args)
    print(json.dumps({'session': result['session'], 'phase': args.phase, 'evidence': str(args.output.resolve()),
                      'analysis': result.get('analysis'), 'post_health_recorded': 'post_health' in result,
                      'owned_directory_removed': result.get('owned_directory_removed', False)}, indent=2))


if __name__ == '__main__':
    main()
