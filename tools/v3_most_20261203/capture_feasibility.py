"""Read retained startup ordering and SocketIPC retry code; never execute target code.

This audit cannot establish a vehicle reconnect from the presence of retry code.
All reports are exclusive new files. Original firmware/configurations stay private.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

from elftools.elf.elffile import ELFFile
from elf_audit import View

ROOT = Path(__file__).resolve().parents[4]
REPO = Path(__file__).resolve().parents[2]
MOST_SHA = 'b114af0fed2a02a89245c133b79f68e0df0120084b5b67ab1fb4abba444af511'


def evidence(path):
    return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def fields(element):
    result = {}
    for child in element:
        result.setdefault(child.tag, []).append(child.text or '')
    return result


def startup(path):
    root = ET.parse(path).getroot()
    processes = [fields(e) for e in root.findall('.//Process')]
    interfaces = {e.findtext('Number'): fields(e) for e in root.findall('.//Interface')}
    selected = [p for p in processes if p['Number'][0] in
                ('9','10','17','76','77','98','104','105','106','107')]
    most = [p for p in processes if p['Name'] == ['/opt/sys/bin/most']]
    assert len(most) == 3
    assert all(p['RequiresInterface'] == ['52', '36'] for p in most)
    assert most[0]['RequiresTimedInterface'] == ['']
    assert all(p['RequiresTimedInterface'] == ['20'] for p in most[1:])
    assert interfaces['20']['Name'] == ['/proc/mount/dev/ipc/ipc25']
    assert interfaces['59']['Name'] == ['veom0']
    candidates = [p for p in processes if re.search(
        r'tcpdump|passive[-_]capture|continuous[-_]capture|passive_socketipc|supra-resident',
        ' '.join(p.get('Name', []) + p.get('Args', [])), re.I)]
    assert not candidates, 'New named recorder entry: reassess ordering before reusing this decision'
    return dict(**evidence(path), process_count=len(processes), selected=selected,
                relevant_interfaces={k: interfaces[k] for k in ('6','20','29','36','42','52','59','62','63')},
                named_independent_packet_recorder_entries=candidates,
                scope='All Process entries in this retained configuration; does not cover unknown vendor launchers.',
                ordering_conclusion='No capture-ready dependency on any MOST variant. HMI list position is not launch ordering.')


def arm_imm(word):
    value, shift = word & 255, ((word >> 8) & 15)*2
    return ((value >> shift) | (value << (32-shift))) & 0xffffffff


def connection(path):
    assert evidence(path)['sha256'] == MOST_SHA
    view = View(path)
    with path.open('rb') as f:
        elf = ELFFile(f)
        rel = elf.get_section_by_name('.rel.plt')
        symbols = elf.get_section(rel['sh_link'])
        names = {r['r_offset']: symbols.get_symbol(r['r_info_sym']).name
                 for r in rel.iter_relocations()}

    def import_at(address):
        a,b,c = struct.unpack('<III', view.read(address,12))
        if a & 0xfffff000 != 0xe28fc000 or b & 0xfffff000 != 0xe28cc000 or c & 0xfffff000 != 0xe5bcf000:
            return None
        got = address+8+arm_imm(a)+arm_imm(b)+(c & 4095)
        return names.get(got)

    blocks = []; calls = {}
    for start,end in ((0x185ed0,0x185fc4),(0x185fd8,0x1861f8)):
        lines = view.dump(start,end-start)
        for i,line in enumerate(lines):
            match = re.search(r'^([0-9a-f]+) bl #0x([0-9a-f]+)$',line)
            if match:
                name = import_at(int(match[2],16))
                if name:
                    calls['0x'+match[1].lstrip('0')] = name
                    lines[i] += ' ; '+name
            match = re.search(r'^([0-9a-f]+) ldr r[01], \[pc, #0x([0-9a-f]+)\]$',line)
            if match:
                literal = int(match[1],16)+8+int(match[2],16)
                address = struct.unpack('<I',view.read(literal,4))[0]
                try:
                    raw = view.read(address,350).split(b'\0',1)[0]
                    if raw and all(c in (9,10,13) or 32 <= c < 127 for c in raw):
                        lines[i] += ' ; '+repr(raw.decode())
                except ValueError:
                    pass
        blocks.extend(lines+[''])
    expected = {'0x185f1c':'recv','0x185f0c':'read','0x186190':'connect',
                '0x1861c4':'close','0x1861dc':'close','0x1861f0':'_ZN17HBOperatingSystem7sleepMsEj'}
    assert all(calls.get(pc) == name for pc,name in expected.items()), calls
    return dict(**evidence(path), analysis='Static instruction and ELF relocation audit; no native or vehicle execution.',
                imported_calls=calls,
                tcp_connect='0x186190; failure closes at 0x1861c4, then HBOperatingSystem::sleepMs(1000) at 0x1861ec/0x1861f0 and branch 0x186014',
                connected_receive='0x1861d4 -> 0x185ed0; TCP recv at 0x185f1c; EOF/error returns via 0x185fb8',
                reconnect='After receive returns: close 0x1861dc, sleepMs(1000) at 0x1861f0, loop 0x186014; conditional on transport ending.',
                limit='Retries prove a conditional capability, not an observed natural trigger, cadence or recorder survival across ignition.'), blocks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='New private directory')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    configs = [ROOT/'outputs/persistent-offline-2026-11-16/starter-before.cfg',
               ROOT/'outputs/most-canvas-live-2026-11-19/preflight/files/f4afd63f4d9de5a9-starter.cfg']
    expected = ['8d99223442a822973547ba0522e2e58ecdc908a5aaf86cb5f6ff868cf7b14772',
                '813ee236ccf33eea80842ac9da0783c95fba895acd9f8f40048a0db53904a65c']
    assert [evidence(p)['sha256'] for p in configs] == expected, 'New configuration: re-audit scope'
    native, blocks = connection(ROOT/'outputs/headunit-capture/offline-analysis/most')
    source_rows = []
    for name,pattern in [('persistent_boot_gate.c',r'vlan73|execl.*resident'),
                         ('supra_resident.cpp',r'startup.pcap|pcap_open_live|stream.ethernet|r.capture')]:
        path = REPO/'tools'/name
        source_rows.append(dict(**evidence(path), lines=[dict(line=i,text=line)
                           for i,line in enumerate(path.read_text().splitlines(),1) if re.search(pattern,line)]))
    old = ROOT/'outputs/v3-most-rx-2026-12-03/coverage-context.json'
    context = json.loads(old.read_text())
    appstarter = ROOT/'outputs/car-session-consolidated-2026-11-16/bundle/files/20227c47f4f97b5b-Appstarter.ini'
    app_lines = [dict(line=i,text=line) for i,line in enumerate(appstarter.read_text().splitlines(),1)
                 if line.strip() and not line.lstrip().startswith(';')]
    assert not any('most' in r['text'].lower() or 'capture' in r['text'].lower() for r in app_lines)
    result = dict(configurations=[startup(p) for p in configs], connection=native,
                  existing_resident_sources=source_rows, prior_coverage=evidence(old),
                  navigation_appstarter=dict(**evidence(appstarter),active_lines=app_lines,
                      scope='NavigationPositioning/Basic/Fully launch entries, no MOST or independent recorder launch.'),
                  retained_connection_logs=context['retained_socket_and_interface_evidence'],
                  decision=dict(pre_connection_independent_recorder_established=False,
                                observed_natural_reconnect_established=False,
                                independent_midstream_boundary_witness_established=False,
                                complete_startup_capture_ready=False,
                                reason='Missing early-start ordering or an evidenced natural reconnect window; retry code alone supplies neither.'),
                  scope='Retained configurations, exact connection loop, existing recorder launch sources and previously audited original recordings. Not universal absence.')
    (args.out/'startup-and-retry-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    (args.out/'connection-annotated.txt').write_text('\n'.join(blocks)+'\n')
    print(json.dumps(dict(configurations=len(configs), native_calls=len(native['imported_calls']), **result['decision'])))


if __name__ == '__main__':
    main()
