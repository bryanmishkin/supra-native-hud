"""Full-area composition of our V2 artwork. All values are simulated."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
def frame(folder,index):
    raw=(Path(folder)/f'dashboard-{index:02d}.bgra').read_bytes()
    panel=Image.frombytes('RGBA',(230,36),raw,'raw','BGRA')
    # Preserve source antialiasing; interpolated scaling greatly increases the
    # encoded message and the native endpoint rejected the larger first trial.
    panel=panel.resize((408,64),Image.Resampling.NEAREST)
    channels=panel.split()
    panel=Image.merge('RGBA',tuple(c.point(lambda v:round(v*95/255)) for c in channels[:3])+(channels[3],))
    im=Image.new('RGBA',(408,132),(0,0,0,255));im.paste(panel,(0,32))
    d=ImageDraw.Draw(im);font=ImageFont.load_default(size=12)
    d.text((8,8),'PERFORMANCE',font=font,fill=(95,95,95,255))
    d.text((291,8),'SIMULATED',font=font,fill=(0,70,80,255))
    d.line((8,25,399,25),fill=(30,35,40,255))
    d.text((8,111),f'EXTERNAL FRAME {index:02d}',font=font,fill=(70,70,70,255))
    d.text((263,111),'GEAR UNVALIDATED',font=ImageFont.load_default(size=10),fill=(45,45,45,255))
    for x,y,sx,sy in ((0,0,1,1),(407,0,-1,1),(0,131,1,-1),(407,131,-1,-1)):
        d.line((x,y,x+sx*5,y),fill=(95,95,95,255));d.line((x,y,x,y+sy*5),fill=(95,95,95,255))
    return im
