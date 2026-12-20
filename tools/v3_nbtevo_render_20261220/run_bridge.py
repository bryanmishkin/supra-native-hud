#!/usr/bin/env python3
"""Pinned OSS encoder -> B00E -> retained modified-emulator adapter -> TestBmp.

This is NOT the OSS MOST/C05 transport and NOT a stock receiver binding. The
host substitutes only the test-image generator and encoder dependency in the
existing lifecycle harness. All guest changes are the retained adapter manifest.
"""
import argparse
import ctypes
import difflib
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw


PIN = 'a952156a4255cc45b859c33d9484ff01d770e33f'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def marker_frame(folder, index):
    """Original full-area cards. Values are deliberate low-intensity RGB pixels."""
    im = Image.new('RGBA', (408,132), (0,0,0,255))
    d = ImageDraw.Draw(im)
    colors = [(95,0,0,255),(0,95,0,255),(0,0,95,255),(95,95,0,255)]
    for box,c in zip(((0,0,11,11),(396,0,407,11),(0,120,11,131),(396,120,407,131)),colors):
        d.rectangle(box,fill=c)
    d.rectangle((0,0,407,131),outline=(80,80,80,255),width=1)
    for band in range(6):
        x=20+band*62
        c=colors[(band+index%2)%4]
        d.rectangle((x,28,x+49,99),fill=c if index%2 else (c[2],c[0],c[1],255))
    d.text((125,13),f'EXTERNAL {"A" if index%2==0 else "B"} / {index:02d}',fill=(95,95,95,255))
    # The exact edge-adjacent marker also distinguishes every generation.
    d.rectangle((16,108,16+index*15,116),fill=(45,70,95,255))
    return im


def build_codec(source, out):
    actual=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip()
    assert actual==PIN,actual
    assert not subprocess.check_output(['git','-C',str(source),'status','--porcelain'],text=True).strip()
    out.mkdir(exist_ok=False)
    original={}
    for name in ('bitmap.c','bitmap.h','hud.h','sltypes.h','util.c'):
        p=source/'src'/name
        original[name]=digest(p)
        shutil.copyfile(p,out/name)
    for name in ('LICENSE','NOTICE'):
        shutil.copyfile(source/name,out/name)
    header=(out/'bitmap.h').read_text()
    changed=header.replace('#define BMP_MAX_W 320','#define BMP_MAX_W 408').replace('#define BMP_MAX_H 200','#define BMP_MAX_H 132')
    assert changed!=header
    (out/'bitmap.h').write_text(changed)
    (out/'host-canvas.patch').write_text(''.join(difflib.unified_diff(header.splitlines(True),changed.splitlines(True),fromfile='a/src/bitmap.h',tofile='b/src/bitmap.h')))
    (out/'encoder.c').write_text('''#include "bitmap.h"
#include <stddef.h>
int encode_008(const unsigned char *bgra, size_t size, unsigned char *out, int cap) {
    static struct bmp b;
    size_t i;
    if (size != 408u*132u*4u) return -2;
    bmp_init(&b,408,132,0);
    for (i=0;i<408u*132u;i++)
        b.px[i]=(u32)bgra[i*4]|((u32)bgra[i*4+1]<<8)|((u32)bgra[i*4+2]<<16)|((u32)bgra[i*4+3]<<24);
    g_bmp_fmt=BMPF_ARGB32;
    g_bmp_raw=g_bmp_tga=g_bmp_rowsplit=g_bmp_flaginv=g_bmp_litonly=g_bmp_rowpad=0;
    return bmp_rle32(&b,out,cap);
}
''')
    command=['clang','-dynamiclib','-O2','-Wall','-Wextra','-I',str(out),str(out/'encoder.c'),str(out/'bitmap.c'),str(out/'util.c'),'-o',str(out/'encoder.dylib')]
    (out/'compile-command.json').write_text(json.dumps(command,indent=2)+'\n')
    r=subprocess.run(command,text=True,capture_output=True)
    (out/'compile.stdout').write_text(r.stdout);(out/'compile.stderr').write_text(r.stderr)
    assert r.returncode==0,r.stderr
    receipt=dict(source_commit=actual,source_hashes=original,command=command,compiler=subprocess.check_output(['clang','--version'],text=True),
        binary_sha256=digest(out/'encoder.dylib'),mode='BMPF_ARGB32; raw/TGA/rowsplit/flaginv/litonly/rowpad disabled',
        canvas_change='Host bitmap.h maximum changed from 320x200 to 408x132; bitmap.c unchanged.',
        scope='Encoder only. No C05, type83 framing, segmentation, tx1/4, F80 handles, or receiver admission inferred.')
    (out/'build.json').write_text(json.dumps(receipt,indent=2)+'\n')
    lib=ctypes.CDLL(str(out/'encoder.dylib'))
    lib.encode_008.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_int]
    lib.encode_008.restype=ctypes.c_int
    def encode(raw):
        dst=ctypes.create_string_buffer(65500)
        n=lib.encode_008(raw,len(raw),dst,len(dst))
        if n<0: raise ValueError('Pinned encoder refused input: '+str(n))
        return dst.raw[:n]
    return encode


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workspace',type=Path,required=True)
    ap.add_argument('--experiment',type=Path,required=True)
    ap.add_argument('--source',type=Path,required=True)
    a=ap.parse_args()
    root,experiment,source=(p.resolve() for p in (a.workspace,a.experiment,a.source))
    assert experiment.is_dir() and not (experiment/'scene').exists()
    shutil.copyfile(__file__,experiment/'executed-nbtevo-bridge.py')
    toolkit=root/'work/supra-native-hud/tools'
    adapter=toolkit/'emulator_picture_selection_008/external-dashboard'
    autonomous=adapter.parent/'autonomous-native'
    sys.path[:0]=[str(toolkit),str(adapter),str(autonomous)]
    encode=build_codec(source,experiment/'oss-codec')
    # Explicit host dependency replacement; no guest memory writes or calls.
    import ric_rle32
    ric_rle32.encode_bgra=encode
    import external_client
    external_client.frame=marker_frame
    saved=experiment/'executed-nbtevo-bridge.py'
    shutil.copyfile(__file__,saved)
    os.environ['EXTERNAL_DASHBOARD_ART']=str(experiment)
    sys.argv=[str(adapter/'run.py'),'--workspace',str(root),'--experiment',str(experiment)]
    runpy.run_path(str(adapter/'run.py'),run_name='__main__')


if __name__=='__main__':main()
