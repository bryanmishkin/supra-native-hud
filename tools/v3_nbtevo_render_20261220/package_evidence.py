#!/usr/bin/env python3
"""Package an allowlisted render record, excluding firmware and memory dumps.

Identical PNG files are stored once; image-aliases.json retains every original
filename and digest. materialize_images.py restores these names for analysis.
This archive is evidence, not a receiver installation or self-contained SDK.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile


REPORT = 'V3-NBTEVO-HUD-Sport-008-Render-Closure-2026-12-20.md'
ARCHIVE = 'V3-NBTEVO-HUD-Sport-008-Render-Evidence-2026-12-20.zip'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--destination', type=Path, required=True)
    a = p.parse_args()
    root, evidence, out = (x.resolve() for x in (a.workspace, a.evidence, a.destination))
    repo = Path(__file__).resolve().parents[2]
    commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    assert not out.exists(), 'Refuse existing evidence destination'
    out.mkdir(parents=True)
    stage = out / 'contents'
    stage.mkdir()
    records = []

    def add(source, name, category):
        source = Path(source)
        target = stage / name
        assert source.is_file() and not target.exists(), (source, target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        records.append(dict(filename=name, bytes=target.stat().st_size,
                            sha256=sha(target.read_bytes()), evidence=category,
                            source_commit=commit, retained_source=str(source)))

    add(repo / 'docs' / REPORT, REPORT, 'closure report')
    for source in sorted(Path(__file__).parent.glob('*.py')):
        add(source, 'tools/' + source.name, 'new research source')
    for name in ('coverage.json', 'modified-application-manifest.json',
                 'runtime-source-identities.json', 'checkpoint-archive-search.json',
                 'refusal-control.json', 'final-tool-validation.json',
                 'bridge-a-console.log', 'bridge-b-console.log', 'bridge-b-prepare.json'):
        add(evidence / name, 'records/' + name, 'research receipt; inspect internal scope')
    # Every permitted scalar receipt and executed harness source is preserved.
    for run in ('runtime-a', 'bridge-b'):
        directory = evidence / run
        for source in sorted(directory.iterdir()):
            if source.is_file() and source.suffix in ('.json', '.jsonl', '.log', '.py', '.gif', '.txt'):
                add(source, run + '/' + source.name, 'paired-emulator execution receipt')
    for source in sorted((evidence / 'bridge-b/scene').iterdir()):
        if not source.is_file():
            continue
        if source.suffix in ('.json', '.jsonl', '.log', '.py') or source.name.startswith('wire-'):
            add(source, 'bridge-b/scene/' + source.name,
                'external synthetic artwork wire' if source.name.startswith('wire-') else 'paired-emulator observation')
    for run in ('bridge-a', 'bridge-b'):
        for source in sorted((evidence / run / 'oss-codec').iterdir()):
            if source.is_file():
                add(source, run + '/oss-codec/' + source.name,
                    'failed host compile' if run == 'bridge-a' else 'pinned open-source encoder build')
    adapter = root / 'outputs/v3-dashboard-contention-2026-12-04/build-b'
    for name in ('component-source.c', 'component.ld', 'component.bin', 'compile.stdout', 'compile.stderr'):
        add(adapter / name, 'adapter/' + name, 'retained emulator-only adapter; no OEM binary')
    toolkit = root / 'work/supra-native-hud/tools/emulator_picture_selection_008'
    add(toolkit / 'autonomous-native/prepare.py', 'adapter/prepare.py', 'retained isolated-image preparation source')
    for name in ('q_ser0.txt', 'q_ser1.txt', 'q_log.txt', 'k_log.txt',
                 'link-proxy.stderr', 'link-proxy.report.json', 'link-proxy.launch.json',
                 'link-proxy.transform-source.py', 'link-proxy.proxy-source.py', 'ports.json'):
        add(evidence / 'bridge-b/work/supra-mid/run' / name,
            'bridge-b/emulator-logs/' + name, 'emulator logs / disclosed warning mediation')

    aliases = []
    image_hashes = set()
    for base in ('runtime-a', 'bridge-b/scene'):
        for source in sorted((evidence / base).glob('*.png')):
            digest = sha(source.read_bytes())
            object_name = 'image-objects/' + digest + '.png'
            kind = 'input artwork; NOT a HUD screenshot' if source.name.startswith('expected-') else 'actual emulator GPU capture'
            if digest not in image_hashes:
                add(source, object_name, kind)
                image_hashes.add(digest)
            aliases.append(dict(filename=base + '/' + source.name, object=object_name,
                                sha256=digest, bytes=source.stat().st_size, evidence=kind))
    (stage / 'image-aliases.json').write_text(json.dumps(aliases, indent=2) + '\n')
    (stage / 'materialize_images.py').write_text('''"""Recreate exact PNG names from archive objects; never overwrite evidence."""
import hashlib,json
from pathlib import Path
r=Path(__file__).resolve().parent
for row in json.loads((r/'image-aliases.json').read_text()):
 data=(r/row['object']).read_bytes()
 assert hashlib.sha256(data).hexdigest()==row['sha256']
 p=r/row['filename'];p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  assert p.read_bytes()==data, p
 else:
  with p.open('xb') as f:f.write(data)
print('All original PNG names restored and verified')
''')
    (stage / 'README.md').write_text('''# Render evidence — 20 December 2026

Read the closure report first. Stock decision E; modified-emulator render passed.
This bundle contains NO receiver firmware, kernel image, private vehicle capture,
memory dump or installation package. Exact inputs remain separately retained.

Run `python3 materialize_images.py` after extraction to restore all original PNG
filenames. Identical images are stored once without changing their bytes.
`expected-*.png` are source artwork, NOT HUD screenshots. Actual screenshots and
the presentation GIF have independent receipt hashes. The GIF is palette converted.

`artifact-index.json` hashes every included member except itself. The outer ZIP
verification receipt is saved beside the ZIP. The executed wrapper source and final
source are both retained; the final wrapper only adds earlier compiler-command
recording. The final frame auditor was rerun against copies and yielded identical
results. Native memory snapshots are intentionally omitted; typed observations,
wire records, complete screenshots and original local evidence remain available.

Original/modified firmware byte arrays are excluded from the patch manifest;
every changed region has its address, size, original/replacement digest and reason.
Reproduction requires the separately retained original inputs and project toolkit.
This archive does not grant rights to redistribute separately held OEM material.
''')
    # Hash all generated metadata too. Never put the index inside its own digest set.
    known = {r['filename'] for r in records}
    for f in sorted(stage.rglob('*')):
        if f.is_file() and f.relative_to(stage).as_posix() not in known:
            records.append(dict(filename=f.relative_to(stage).as_posix(), bytes=f.stat().st_size,
                                sha256=sha(f.read_bytes()), evidence='archive metadata', source_commit=commit))
    records.sort(key=lambda r: r['filename'])
    (stage / 'artifact-index.json').write_text(json.dumps(dict(source_commit=commit, files=records), indent=2) + '\n')
    archive = out / ARCHIVE
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(stage.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == {r['filename'] for r in records} | {'artifact-index.json'}
        for row in records:
            data = z.read(row['filename'])
            assert len(data) == row['bytes'] and sha(data) == row['sha256'], row['filename']
        for row in aliases:
            assert sha(z.read(row['object'])) == row['sha256']
    result = dict(archive=archive.name, bytes=archive.stat().st_size,
                  sha256=sha(archive.read_bytes()), source_commit=commit,
                  indexed_members=len(records), original_png_names=len(aliases),
                  unique_png_objects=len(image_hashes), every_member_verified=True,
                  firmware_and_memory_dumps_excluded=True)
    (out / 'archive-verification.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(repo / 'docs' / REPORT, out / REPORT)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
