#!/usr/bin/env python3
"""Compose a comparison from native C++ PNG output, without redrawing HUD pixels.

Requires Pillow and DejaVu Sans Condensed regular/bold fonts.
Example:
  python3 compose_tach_appearance_preview.py --input-dir build/tach-previews --output-dir docs/images
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

STYLES=('Basic','Orbit','Converge')
PALETTE={
    'Cyan':(90,210,255), 'White':(240,245,250), 'Green':(80,230,140),
    'Amber':(255,190,55), 'Blue':(80,145,255), 'Purple':(190,115,255),
}
DESCRIPTION={
    'Basic':'Rising tach with RPM, PSI, HP, TQ and gear together in the bottom row.',
    'Orbit':'Gear inside an RPM arc, large engine-speed readout and grouped telemetry.',
    'Converge':'Large central gear with RPM and boost above the inward-filling wings.',
}
FOOTER='Actual C++ output · synthetic readings · emulator and vehicle validation pending'

class Composer:
    def __init__(self,input_dir,output_dir,font_dir=None):
        self.input_dir=input_dir
        self.output_dir=output_dir
        self.font_dir=font_dir
        self.frames={}
        self.sources={}
        output_dir.mkdir(parents=True,exist_ok=True)

    def font(self,size,bold=False):
        name='DejaVuSansCondensed-Bold.ttf' if bold else 'DejaVuSansCondensed.ttf'
        return ImageFont.truetype(str(self.font_dir/name) if self.font_dir else name,size)

    def frame(self,style,color='Cyan',state='normal'):
        name=f'{style}-{color}-{state}.png'
        if name not in self.frames:
            path=self.input_dir/name
            with Image.open(path) as source:
                assert source.size==(230,36),f'{name}: expected 230x36'
                im=source.convert('RGB')
            raw_path=path.with_suffix('.bgra')
            raw_verified=False
            if raw_path.exists():
                raw=raw_path.read_bytes()
                assert len(raw)==33120 and all(a==255 for a in raw[3::4]),f'{name}: incorrect BGRA contract'
                raw_image=Image.frombytes('RGBA',(230,36),raw,'raw','BGRA').convert('RGB')
                assert ImageChops.difference(im,raw_image).getbbox() is None,f'{name}: PNG differs from BGRA'
                raw_verified=True
            self.frames[name]=im
            self.sources[name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                'size':[230,36],'matched_bgra_when_present':raw_verified}
        return self.frames[name]

    def place(self,canvas,style,color,state,x,y,scale):
        assert isinstance(scale,int) and scale>=1
        im=self.frame(style,color,state)
        canvas.paste(im.resize((230*scale,36*scale),Image.Resampling.NEAREST),(x,y))

    def row(self,canvas,style,y,number=None):
        d=ImageDraw.Draw(canvas)
        d.rounded_rectangle((28,y,1452,y+219),radius=12,fill='#111c23',outline='#293b43')
        heading=f'{number:02d}  {style}' if number is not None else style
        d.text((47,y+12),heading,font=self.font(25,True),fill='#edf4f5')
        d.text((47,y+46),DESCRIPTION[style],font=self.font(16),fill='#b0c0c7')
        for x,state,label,color in [(47,'normal','NORMAL · 4250 RPM · SHIFT CUE OFF','#5ad2ff'),
                                    (747,'shift','SHIFT POINT · 6700 RPM · CUE ON','#ff973c')]:
            d.text((x,y+79),label,font=self.font(14,True),fill=color)
            self.place(canvas,style,'Cyan',state,x,y+104,3)

    def board(self):
        board=Image.new('RGB',(1480,1310),'#0b1116');d=ImageDraw.Draw(board)
        d.text((40,25),'BASIC / ORBIT / CONVERGE',font=self.font(34,True),fill='#f3f6f7')
        d.text((40,73),'Native 230 x 36 output. Main samples enlarged 3x; color examples enlarged 2x.',font=self.font(18),fill='#adbdc7')
        for i,(name,color) in enumerate(PALETTE.items()):
            x=40+i*235
            d.rounded_rectangle((x,116,x+27,143),radius=4,fill=color)
            d.text((x+38,116),name+(' (default)' if name=='Cyan' else ''),font=self.font(18,True),fill='#e6edf2')
        for i,style in enumerate(STYLES):
            self.row(board,style,173+i*230,i+1)
        d.text((40,882),'ONE TACH COLOR SETTING ACROSS ALL THREE VIEWS',font=self.font(22,True),fill='#eff6f8')
        examples=[('Orbit','White'),('Converge','Green'),('Orbit','Amber'),
                  ('Converge','Blue'),('Orbit','Purple'),('Converge','Cyan')]
        for i,(style,color) in enumerate(examples):
            x=40+(i%3)*480;y=924+(i//3)*122
            d.text((x,y),f'{style} / {color}',font=self.font(17,True),fill=PALETTE[color])
            self.place(board,style,color,'normal',x,y+27,2)
        d.text((40,1190),'Numbers stay white. Shift cues and Basic warning-zone colors remain independent of the base color.',font=self.font(18),fill='#b3c3cb')
        d.text((40,1222),'6700 RPM is the example threshold. The right column shows the ON state.',font=self.font(18),fill='#b3c3cb')
        d.text((40,1261),FOOTER,font=self.font(19),fill='#e0eaf0')
        board.save(self.output_dir/'tach-views-and-colors.png')

    def individual(self,style):
        canvas=Image.new('RGB',(1480,283),'#0b1116')
        self.row(canvas,style,12)
        d=ImageDraw.Draw(canvas)
        d.text((40,248),'Native 230 x 36, enlarged 3x. '+FOOTER,font=self.font(16),fill='#bdcbd3')
        canvas.save(self.output_dir/f'tach-{style.lower()}-normal-and-shift.png')

    def run(self):
        # Validate all 36 source frames; the board uses a selected subset.
        for style in STYLES:
            for color in PALETTE:
                for state in ('normal','shift'):
                    self.frame(style,color,state)
        self.board()
        for style in STYLES:self.individual(style)
        report={'input_kind':'Actual C++ renderer PNG exports','native_size':[230,36],
                'hud_resampling':'integer nearest neighbor only','main_scale':3,'color_example_scale':2,
                'synthetic_readings':True,'receiver_emulator_validation':False,'vehicle_validation':False,
                'source_frames':self.sources,
                'output_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(self.output_dir.glob('*.png'))}}
        (self.output_dir/'composition-source-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
        print(self.output_dir/'tach-views-and-colors.png')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-dir',type=Path,required=True,help='Directory with Style-Color-state.png native frames; optional matching .bgra files are checked.')
    p.add_argument('--output-dir',type=Path,required=True,help='Directory for the composed board, three view comparisons and source manifest.')
    p.add_argument('--font-dir',type=Path,help='Directory containing DejaVuSansCondensed.ttf and DejaVuSansCondensed-Bold.ttf, if not discoverable by Pillow.')
    a=p.parse_args()
    Composer(a.input_dir,a.output_dir,a.font_dir).run()

if __name__=='__main__':main()
