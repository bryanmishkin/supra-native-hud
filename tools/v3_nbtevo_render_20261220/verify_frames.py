#!/usr/bin/env python3
"""Additional evidence audit: fresh GPU exports and original edge markers.

Input/decoder PNGs are never substituted for a display capture. This auditor
uses the existing full-wire/native-ownership audit, then requires a fresh actual
HUD PNG for every unique externally uploaded card and verifies all four edges.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image


def sha(data):return hashlib.sha256(data).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('experiment',type=Path)
    a=p.parse_args();run=a.experiment.resolve();scene=run/'scene'
    acceptance=json.loads((scene/'acceptance.json').read_text());assert acceptance['passed']
    rows=json.loads((scene/'external-observations.json').read_text())
    report=json.loads((scene/'external-report.json').read_text())
    uploads=[r for r in report['records'] if r['method']==3]
    selected=[];frames=[]
    for i in range(24):
        upload=next(r for r in uploads if r['frame']==i)
        candidates=[r for r in rows if r['frame']==i and r['exports']['hud']['mtime_ns']>upload['completed_wall_ns']]
        assert candidates,('No fresh GPU export',i)
        row=min(candidates,key=lambda r:r['monotonic'])
        filename=row['label']+'-hud.png';path=scene/filename
        assert sha(path.read_bytes())==row['exports']['hud']['sha256']
        actual=Image.open(path).convert('RGB');expected=Image.open(scene/f'expected-{i:02d}.png').convert('RGB')
        assert actual.size==(480,240) and expected.size==(408,132)
        crop=actual.crop((36,54,444,186));assert crop.tobytes()==expected.tobytes()
        for box in ((0,0,12,12),(396,0,408,12),(0,120,12,132),(396,120,408,132)):
            marker=crop.crop(box);assert marker.tobytes()==expected.crop(box).tobytes()
            assert len(marker.getcolors(maxcolors=144))>1
        selected.append(dict(frame=i,source_sequence=upload['sequence'],source_completed_ns=upload['completed_wall_ns'],
            actual_png=filename,actual_png_sha256=sha(path.read_bytes()),export_mtime_ns=row['exports']['hud']['mtime_ns'],
            crop_rgb_sha256=sha(crop.tobytes()),all_four_edge_markers_exact=True))
        frames.append(actual)
    assert len({r['crop_rgb_sha256'] for r in selected})==24
    result=dict(passed=True,evidence='paired-emulator observation; modified application',dimensions=[408,132],hud_resolve=[480,240],
        region=[36,54,444,186],unique_frames=24,fresh_actual_gpu_exports=True,all_four_edges=True,
        records=selected,whole_display_cleanup=acceptance['cleanup_both_complete_displays_exact'],
        stock_path_proven=False,presentation_note='GIF is a palette-converted sequence of actual PNGs; PNG/wire hashes are authoritative.')
    with (scene/'fresh-frame-acceptance.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    frames[0].save(run/'actual-hud-sequence.gif',save_all=True,append_images=frames[1:],duration=550,loop=0)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))


if __name__=='__main__':main()
