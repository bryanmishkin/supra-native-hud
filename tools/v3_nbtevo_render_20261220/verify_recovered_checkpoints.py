#!/usr/bin/env python3
"""Audit recovered reports/results without repeating closed decoder experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from PIL import Image


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,required=True)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists(): p.error('Refusing to overwrite evidence')
    recovered=a.evidence/'recovered'
    recovery=json.loads((a.evidence/'checkpoint-recovery.json').read_text())
    archives=[]
    for row in recovery:
        path=recovered/row['name']
        assert sha(path)==row['sha256'] and path.stat().st_size==row['bytes']
        if path.suffix=='.zip':
            with zipfile.ZipFile(path) as z:
                assert z.testzip() is None
                archives.append({'name':path.name,'members':len(z.infolist()),'crc_passed':True})
                for name in z.namelist():
                    if name.endswith('/'): continue
                    assert (recovered/path.stem/name).read_bytes()==z.read(name)
    old=recovered/'V3-NBTEVO-HUD-Sport-008-Evidence-2026-12-20'
    source=[]
    for name in ('bitmap.c','bitmap.h','util.c','sltypes.h','hud.h'):
        archived=old/'upstream'/name
        pinned=a.workspace/'work/nbtevo-hud-sport-20261220/src'/name
        assert archived.read_bytes()==pinned.read_bytes()+b'\n'
        source.append({'name':name,'archive_sha256':sha(archived),'pinned_sha256':sha(pinned),
                       'difference':'exactly one appended LF; not byte-identical source snapshots'})
    results=json.loads((old/'evidence/results.json').read_text())
    assert len(results['cases'])==12
    for c in results['cases']:
        assert c['returned'] and c['guard_intact'] and not c['stop_reason']
        assert c['matches_bgra']==(c['codec']=='rle32-argb')
        assert c['matches_rgba']==(c['codec']=='rle32-abgr')
        if c['codec']!='rle16':
            expected=Image.open(old/'evidence'/f"{c['case']}-source.png").convert('RGBA')
            actual=Image.open(old/'evidence'/f"{c['case']}-{c['codec']}-decoded.png").convert('RGBA')
            assert expected.size==actual.size and expected.tobytes()==actual.tobytes()
    cache=json.loads((old/'evidence/cache-and-package.json').read_text())
    assert len(cache['cases'])==2
    assert all(c['exact_native_decoded_rgba'] and c['exact_named_native_bitmap_pixels'] and c['named_cleanup'] for c in cache['cases'])
    result={'scope':__doc__,'recovered':recovery,'archives':archives,'source_comparison':source,
       'historical_cases_checked':12,'historical_decoded_png_pairs_checked':8,'historical_cache_cases_checked':2,
       'reexecuted_decoder':False,'stock_endpoint_present_in_recovered_results':False,
       'reproduction_gap':'verify.py expects adapted/libbitmap.so; the original ZIP omits that built host library and adapted directory. Source and declared width adaptation are retained; this check does not claim a fresh reproduction.',
       'classification':'retained historical evidence, independently inspected; not new GPU evidence'}
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'recovered_files':len(recovery),'archives':archives,'source_difference':'one appended LF in each of five inspected source files','historical_png_pairs':8}))


if __name__=='__main__':main()
