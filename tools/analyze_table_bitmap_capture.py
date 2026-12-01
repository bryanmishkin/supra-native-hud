#!/usr/bin/env python3
"""Analyze retained loopback table-bitmap packets and display captures; no IO to car."""
import argparse,json,struct
from pathlib import Path
from PIL import Image
import numpy as np
from b00e_entertainment import decode

def packet(path):
    raw=path.read_bytes()
    header=struct.unpack('>HHIHHBBBB',raw[:16])
    assert len(raw)==header[2]+8
    return header,raw[16:]

def analyze(folder,prefix,baseline):
    requests=sorted(folder.glob(prefix+'-wire-*-request.bin'))
    assert requests
    methods=[];presence=[];controls=[];tables=[];uploads=[]
    for path in requests:
        h,b=packet(path);rh,reply=packet(path.with_name(path.name.replace('-request','-response')))
        assert h[0]==0xb00e and rh[:2]==h[:2] and rh[3:5]==h[3:5] and rh[7:]==(128,0)
        methods.append(h[1])
        if h[1]==2:presence.append(dict(id=hex(int.from_bytes(b[4:8],'big')),present=reply.hex()))
        elif h[1]==3:
            assert reply==b''
            uploads.append(dict(id=hex(int.from_bytes(b[4:8],'big')),body_bytes=len(b)))
        elif h[1]==9:
            assert reply==b''
            controls.append(hex(int.from_bytes(b[4:8],'big')))
        elif h[1]==11:
            assert reply==b''
            model=decode(b)
            tables.append(dict(id=hex(model['model_id']),metadata=model['metadata'],row_count=len(model['rows']),first_row=model['rows'][0] if model['rows'] else []))
        elif h[1] in (4,8):assert reply==b''
    assert len(uploads)==1 and [p['present'] for p in presence]==['00','01','00']
    assert all(p['id']==uploads[0]['id'] for p in presence)
    assert all(c in controls for c in ('0x70','0x71')) and 8 in methods
    displays={}
    for display in ('hud','cluster'):
        a=np.asarray(Image.open(folder/f'{baseline}-{display}.png').convert('RGB'))
        shown=np.asarray(Image.open(folder/f'{prefix}-performance-{display}.png').convert('RGB'))
        clear=np.asarray(Image.open(folder/f'{prefix}-cleared-{display}.png').convert('RGB'))
        assert a.shape==shown.shape==clear.shape
        mask=np.any(a!=shown,axis=2);y,x=np.where(mask)
        displays[display]=dict(changed_pixels=int(mask.sum()),changed_bbox=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)] if len(x) else None,cleanup_changed_pixels=int(np.any(a!=clear,axis=2).sum()))
    return dict(transactions=len(requests),uploads=uploads,presence=presence,controls=controls,tables=tables,displays=displays,car_ready=False,limits='Correlated protocol acknowledgments and screenshot differences. Difference bounds include the factory popup, not just artwork. No proof of full-area rendering, physical car behavior, or same-ID updates.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path);p.add_argument('--prefix',required=True);p.add_argument('--baseline',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=analyze(a.folder,a.prefix,a.baseline);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r['displays']))
