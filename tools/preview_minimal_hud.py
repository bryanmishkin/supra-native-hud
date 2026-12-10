#!/usr/bin/env python3
"""Convert code-rendered BGRA fixtures to previews. Does not edit the concept art."""
import argparse,hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

def run(raw,out):
    out.mkdir(parents=True,exist_ok=True);records={}
    for p in sorted(raw.glob('*.bgra')):
        data=p.read_bytes();assert len(data)==230*36*4
        img=Image.frombytes('RGBA',(230,36),data,'raw','BGRA').convert('RGB')
        img.save(out/(p.stem+'.png'));img.resize((1380,216),Image.Resampling.LANCZOS).save(out/(p.stem+'-6x.png'))
        records[p.stem]=dict(input_sha256=hashlib.sha256(data).hexdigest(),native_size=[230,36],scale='Lanczos enlargement for presentation;230x36 PNG is exact native pixels',source='Actual experimental host renderer with simulated values; not receiver/emulator scanout')
    font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
    small=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',16)
    canvas=Image.new('RGB',(1450,410),(18,18,18));draw=ImageDraw.Draw(canvas)
    draw.text((25,12),'Minimal HUD modes — offline pixel previews',fill=(240,240,240),font=font)
    panels=[('Shift cue','shift-cue-on'),('Shift cue + Ramp tach','shift-tach-ramp'),('Speed only','speed-only'),('Speed alert: active amber phase','speed-alert-amber')]
    for i,(label,name) in enumerate(panels):
        x=25+(i%2)*720;y=52+(i//2)*160
        canvas.paste(Image.open(out/(name+'.png')).resize((690,108),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+115),label,fill=(230,230,230),font=small)
    draw.text((25,380),'230 × 36 source pixels · simulated RPM/speed · captions are outside the HUD image · not installed',fill=(180,180,180),font=small)
    canvas.save(out/'preview-sheet.png')
    seq=[]
    for name,ms in [('speed-only',1000),('speed-alert-amber',500),('speed-only',500),('speed-alert-amber',500),('speed-only',1500)]:
        seq.append((Image.open(out/(name+'-6x.png')),ms))
    # A single presentation sequence, not a capture of the alert state machine.
    seq[0][0].save(out/'speed-alert-preview.gif',save_all=True,append_images=[p for p,_ in seq[1:]],duration=[ms for _,ms in seq])
    records['speed-alert-preview.gif']=dict(source='One-shot illustrative assembly of simulated renderer fixtures; not a captured state-machine or receiver run',duration_ms=4000,loop=False)
    (out/'provenance.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('raw',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.raw,a.out)
