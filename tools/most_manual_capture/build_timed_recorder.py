#!/usr/bin/env python3
"""Build the corrected recorder using only the already pinned local QNX image.

No target access, image download, SDK installation or generated-target execution.
The new prepared/ directory is created once and preserved on failure.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys

FORMAT = 'supra-most-timed-recorder-v1'
IMAGE = 'supra-qnx650-build:local'
IMAGE_ID = 'sha256:52937f3b16f779f85eb89365663979906cb0c8cbe2958c391c35455feb2ab5fb'
SOURCE_NAME = 'passive_socketipc-timed.c'
BINARY_NAME = 'passive_socketipc-timed-qnx'
SOURCE_SHA256 = '134e3ec3b8a70602a3661174d8c82c300d6aa4ea422f32252bbb594c02e66612'
ORIGINAL_SOURCE_SHA256 = '2a19a0169f148bb719602456a0e9ef11f7354ae062063f8cc5458ed9dd2874ef'
ORIGINAL_BINARY_SHA256 = 'f4aa7996d84cd28806b75ecc2d12be40eb8f6363dcf2d04143211e1272d8c576'
ORIGINAL_READELF_SHA256 = '4b0ca9a6a4caf2e85b623d46bdb7b97872f4da7af76cfc05ce60e8b9a6b43443'
NOTICE_SHA256 = '6a21e1b6ce4a0806f7849ac8fea9acb3b0b05b5b056da9f17e4afaac51d7e420'
INTERPRETER = '/usr/lib/ldqnx.so.2'
NEEDED = ['libc.so.3', 'libsocket.so.3']

BUILD_SH = '''#!/bin/sh
set -eu
export QNX_HOST=/opt/qnx650/host/linux/x86
export QNX_TARGET=/opt/qnx650/target/qnx6
export QNX_CONFIGURATION=/etc/qnx
export PATH="$QNX_HOST/usr/bin:$PATH"
test -x "$QNX_HOST/usr/bin/qcc"
test -x "$QNX_HOST/usr/bin/ntoarm-readelf"
cd /output
"$QNX_HOST/usr/bin/qcc" -V4.4.2,gcc_ntoarmv7le -v -Wc,-std=gnu99 \\
  -Wall -Wextra -Werror -O2 passive_socketipc-timed.c \\
  -lpcap -lsocket -o passive_socketipc-timed-qnx
"$QNX_HOST/usr/bin/ntoarm-readelf" -h -l -d -A -V \\
  passive_socketipc-timed-qnx > passive_socketipc-timed-qnx.readelf
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_file(path, expected):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Missing or symlinked input: ' + str(path))
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError('Pinned input hash mismatch: ' + str(path))
    return data


def elf_identity(data):
    """Read ELF32 header, interpreter and DT_NEEDED directly from returned bytes."""
    if len(data) < 52 or data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError('Expected ELF32, little-endian, version 1')
    fields = struct.unpack_from('<HHIIIIIHHHHHH', data, 16)
    typ, machine, version, entry, phoff, shoff, flags, ehsize, phsize, phnum, _, _, _ = fields
    if ehsize != 52 or phsize != 32 or phnum < 1 or phoff+phsize*phnum > len(data):
        raise ValueError('Invalid ELF32 program-header table')
    headers = [struct.unpack_from('<IIIIIIII', data, phoff+i*phsize) for i in range(phnum)]
    for _, offset, _, _, filesz, _, _, _ in headers:
        if offset+filesz > len(data):
            raise ValueError('ELF segment extends beyond the file')
    interp = [h for h in headers if h[0] == 3]
    dynamic = [h for h in headers if h[0] == 2]
    if len(interp) != 1 or len(dynamic) != 1:
        raise ValueError('Expected one interpreter and one dynamic segment')
    raw_interp = data[interp[0][1]:interp[0][1]+interp[0][4]]
    if not raw_interp.endswith(b'\0') or b'\0' in raw_interp[:-1]:
        raise ValueError('Invalid interpreter string')
    interpreter = raw_interp[:-1].decode('ascii')
    d = dynamic[0]
    if d[4] % 8:
        raise ValueError('Invalid dynamic-table length')
    entries = []
    for offset in range(d[1], d[1]+d[4], 8):
        tag, value = struct.unpack_from('<II', data, offset)
        if tag == 0:
            break
        entries.append((tag, value))
    else:
        raise ValueError('Missing dynamic-table terminator')
    strtabs = [value for tag, value in entries if tag == 5]
    strsizes = [value for tag, value in entries if tag == 10]
    if len(strtabs) != 1 or len(strsizes) != 1:
        raise ValueError('Expected one dynamic string table')
    straddr, strsize = strtabs[0], strsizes[0]
    maps = [h[1]+straddr-h[2] for h in headers
            if h[0] == 1 and h[2] <= straddr and straddr+strsize <= h[2]+h[4]]
    if len(maps) != 1:
        raise ValueError('Cannot uniquely map the dynamic string table')
    strings = data[maps[0]:maps[0]+strsize]
    needed = []
    for tag, index in entries:
        if tag != 1:
            continue
        if index >= len(strings):
            raise ValueError('Invalid DT_NEEDED string offset')
        end = strings.find(b'\0', index)
        if end == -1:
            raise ValueError('Unterminated DT_NEEDED string')
        needed.append(strings[index:end].decode('ascii'))
    return {'class': 32, 'byte_order': 'little', 'osabi': data[7],
            'abi_version': data[8], 'type': typ, 'machine': machine,
            'elf_version': version, 'flags': flags,
            'interpreter': interpreter, 'needed': sorted(needed)}


def readelf_abi(text):
    attributes = {}
    for line in text.splitlines():
        match = re.match(r'\s*(Tag_[A-Za-z0-9_]+):\s*(.*?)\s*$', line)
        if match:
            key, value = match.groups()
            if key in attributes:
                raise ValueError('Duplicate ARM ABI attribute: ' + key)
            attributes[key] = value
    if not attributes:
        raise ValueError('Missing ARM ABI attributes in readelf output')
    needed = sorted(re.findall(r'\(NEEDED\)\s+Shared library: \[([^\]]+)\]', text))
    interpreters = re.findall(r'\[Requesting program interpreter: ([^\]]+)\]', text)
    versions = {}
    active = False
    library = None
    for line in text.splitlines():
        if line.startswith('Version needs section '):
            active = True
            continue
        if not active:
            continue
        if line.startswith('Attribute Section:'):
            break
        file_match = re.search(r'\bFile:\s*(\S+)', line)
        if file_match:
            library = file_match.group(1)
            if library in versions:
                raise ValueError('Duplicate version-needed library')
            versions[library] = []
        name_match = re.search(r'\bName:\s*(\S+)\s+Flags:\s*(\S+)', line)
        if name_match:
            if library is None:
                raise ValueError('Version requirement without library')
            versions[library].append(list(name_match.groups()))
    return {'arm_attributes': attributes, 'needed': needed,
            'interpreters': interpreters, 'version_needs': versions}


def check_abi(candidate, original, candidate_readelf, original_readelf):
    baseline = elf_identity(original)
    actual = elf_identity(candidate)
    old_report = readelf_abi(original_readelf)
    new_report = readelf_abi(candidate_readelf)
    checks = {
        'original_is_expected_arm32': baseline['machine'] == 40 and baseline['type'] == 2
            and baseline['osabi'] == 0 and baseline['abi_version'] == 0
            and baseline['flags'] == 0x05000002,
        'elf_identity_matches_original': actual == baseline,
        'interpreter_is_qnx': actual['interpreter'] == INTERPRETER,
        'needed_libraries_are_expected': actual['needed'] == NEEDED,
        'candidate_readelf_agrees_with_binary': new_report['needed'] == actual['needed']
            and new_report['interpreters'] == [actual['interpreter']],
        'original_readelf_agrees_with_binary': old_report['needed'] == baseline['needed']
            and old_report['interpreters'] == [baseline['interpreter']],
        'arm_attributes_match_original': new_report['arm_attributes'] == old_report['arm_attributes'],
        'symbol_version_requirements_match_original': new_report['version_needs'] == old_report['version_needs'],
    }
    return {'passed': all(checks.values()), 'checks': checks,
            'original': baseline, 'candidate': actual,
            'original_readelf_abi': old_report, 'candidate_readelf_abi': new_report,
            'scope': 'Static artifact ABI comparison only. No current target library/import or runtime qualification.'}


def write_new(path, data):
    with path.open('xb') as stream:
        stream.write(data)


def write_json(path, value):
    write_new(path, (json.dumps(value, indent=2, sort_keys=True)+'\n').encode())


def plan(kit):
    return {'format': FORMAT, 'image': IMAGE, 'required_image_id': IMAGE_ID,
            'source': str(kit/'source'/SOURCE_NAME), 'source_sha256': SOURCE_SHA256,
            'output': str(kit/'prepared'), 'binary': BINARY_NAME,
            'downloads': False, 'container_network': 'none',
            'target_access': False, 'target_executable_run': False,
            'command': 'python3 build_timed_recorder.py --build'}


def build(kit):
    output = kit/'prepared'
    if output.exists() or output.is_symlink():
        raise ValueError('prepared/ already exists; preserve it and use a fresh kit copy for another build')
    if any(character in str(output) for character in (',', '\n', '\r')):
        raise ValueError('Kit path is not supported by Docker bind-mount syntax')
    source = checked_file(kit/'source'/SOURCE_NAME, SOURCE_SHA256)
    checked_file(kit/'source'/'passive_socketipc.c', ORIGINAL_SOURCE_SHA256)
    original = checked_file(kit/'target'/'passive_socketipc-qnx', ORIGINAL_BINARY_SHA256)
    old_readelf = checked_file(kit/'provenance'/'passive_socketipc-qnx.readelf', ORIGINAL_READELF_SHA256)
    notice = checked_file(kit/'LIBPCAP-NOTICE.txt', NOTICE_SHA256)
    docker = shutil.which('docker')
    if docker is None:
        raise RuntimeError('Docker is unavailable; nothing was downloaded or built')
    inspected = subprocess.run([docker, 'image', 'inspect', '--format', '{{.Id}}', IMAGE],
                               capture_output=True, timeout=30, check=False)
    if inspected.returncode:
        raise RuntimeError('Pinned local image is unavailable; no pull attempted: '+
                           inspected.stderr.decode('utf-8', 'replace').strip())
    if inspected.stdout.decode('ascii').strip() != IMAGE_ID:
        raise ValueError('Local image ID differs from the required pinned image; refusing build')
    output.mkdir(mode=0o700)
    write_new(output/SOURCE_NAME, source)
    if sha((output/SOURCE_NAME).read_bytes()) != SOURCE_SHA256:
        raise ValueError('Copied build source does not match the pinned corrected source')
    write_new(output/'build.sh', BUILD_SH.encode())
    write_new(output/'LIBPCAP-NOTICE.txt', notice)
    command = [docker, 'run', '--rm', '--pull=never', '--network=none',
               '--platform', 'linux/amd64', '--cap-drop=ALL',
               '--security-opt=no-new-privileges', '--cpus=1', '--memory=1g',
               '--entrypoint', '/bin/sh', '--workdir', '/output',
               '--mount', 'type=bind,src='+str(output)+',dst=/output',
               IMAGE_ID, '/output/build.sh']
    write_json(output/'build-request.json', dict(plan(kit), command_argv=command,
                verified_image_id=IMAGE_ID,
                utc_started=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    with (output/'build.log').open('xb') as log:
        completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                   check=False)
    write_json(output/'build-result.json', {
        'returncode': completed.returncode,
        'utc_finished': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'target_access': False, 'container_network': 'none'})
    if completed.returncode:
        raise RuntimeError('QNX build failed; prepared/build.log is preserved and no manifest was accepted')
    if checked_file(output/SOURCE_NAME, SOURCE_SHA256) != source:
        raise ValueError('Build source changed during compilation')
    binary_path = output/BINARY_NAME
    report_path = output/(BINARY_NAME+'.readelf')
    if binary_path.is_symlink() or report_path.is_symlink():
        raise ValueError('Unexpected symlink in build output')
    binary = binary_path.read_bytes()
    report = report_path.read_bytes()
    if sha(binary) == ORIGINAL_BINARY_SHA256:
        raise ValueError('Build returned the old uncorrected executable')
    abi = check_abi(binary, original, report.decode('utf-8'), old_readelf.decode('utf-8'))
    write_json(output/'abi-checks.json', abi)
    if not abi['passed']:
        raise ValueError('Static ABI comparison failed; inspect prepared/abi-checks.json')
    manifest = {
        'format': FORMAT, 'binary': BINARY_NAME, 'binary_sha256': sha(binary),
        'binary_bytes': len(binary), 'source': SOURCE_NAME, 'source_sha256': SOURCE_SHA256,
        'original_binary_sha256': ORIGINAL_BINARY_SHA256, 'image': IMAGE, 'image_id': IMAGE_ID,
        'abi_checks_passed': True,
        'files_sha256': {name: sha((output/name).read_bytes()) for name in
            (SOURCE_NAME, BINARY_NAME, BINARY_NAME+'.readelf', 'build.sh', 'build.log',
             'build-request.json', 'build-result.json', 'abi-checks.json', 'LIBPCAP-NOTICE.txt')},
        'qualification': {'target_execution_performed': False,
                          'current_target_libraries_qualified': False,
                          'current_target_strong_import_resolution_qualified': False,
                          'bpf_runtime_qualified': False},
        'timing_change': 'Round remaining alarm seconds upward and arm before exclusive claim creation; keep post-claim elapsed check.',
        'timing_limits': 'After arming, ceiling can extend the requested absolute deadline by less than one second. Loader time, pre-arm setup and uninterruptible kernel operations are not bounded by that requested alarm.',
    }
    write_json(output/'manifest.json', manifest)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true', help='perform the local offline build; otherwise print the plan')
    args = parser.parse_args()
    kit = Path(__file__).resolve().parent
    try:
        result = build(kit) if args.build else plan(kit)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('BUILD NOT ACCEPTED: '+str(error), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
