#!/usr/bin/env python3
"""Display pixels written by test_manual_gear_candidate; synthetic input only."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);a=p.parse_args()
    cases=[(3,'N - neutral gate'),(0xc0,'R - engaged')]+[(0x80|(1<<n),str(n+1)+' - engaged') for n in range(6)]+[(1,'Between gears - blank'),(0x3f,'Unlearned - blank'),(0xff,'Invalid - blank')]
    sheet=Image.new('RGB',(980,110+len(cases)*180),'#11151b');draw=ImageDraw.Draw(sheet)
    font=ImageFont.load_default(size=22)
    draw.text((26,16),'Manual gear candidate - existing V2 renderer',font=font,fill='white')
    draw.text((26,48),'Synthetic diagnostic replies. Not a car or receiver-emulator screenshot.',font=ImageFont.load_default(size=18),fill='#e8bd78')
    rows=[]
    for i,(raw,label) in enumerate(cases):
        data=(a.directory/f'raw-{raw:02x}.bgra').read_bytes();assert len(data)==230*36*4
        frame=Image.frombytes('RGBA',(230,36),data,'raw','BGRA').convert('RGB')
        frame.save(a.directory/f'raw-{raw:02x}.png')
        y=95+i*180;draw.text((26,y),f'62 59 40 {raw:02X}   {label}',font=font,fill='white')
        sheet.paste(frame.resize((920,144),Image.Resampling.NEAREST),(26,y+28))
        rows.append(dict(reply=f'625940{raw:02x}',pixels_sha256=hashlib.sha256(data).hexdigest(),label=label))
    sheet.save(a.directory/'manual-gear-candidate.png')
    (a.directory/'manifest.json').write_text(json.dumps(dict(provenance='synthetic UDS -> candidate decoder -> unchanged C++ V2 renderer; not a native receiver capture',frames=rows),indent=2)+'\n')
if __name__=='__main__':main()
