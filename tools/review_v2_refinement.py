"""Review production-rendered synthetic stress frames; no vehicle access."""
import argparse,csv,json,statistics
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
p=argparse.ArgumentParser();p.add_argument('directory',type=Path);a=p.parse_args();d=a.directory
rows=list(csv.DictReader((d/'refinement.csv').open()));assert len(rows)==85
frames=[Image.frombytes('RGBA',(230,36),(d/f'perf-{i:03d}.bgra').read_bytes(),'raw','BGRA') for i in range(85)]
arrays=[np.asarray(im) for im in frames]
lit=[int(r['lit']) for r in rows]
assert all(x<=y for x,y in zip(lit[:23],lit[1:24]))
assert all(x>=y for x,y in zip(lit[24:47],lit[25:48]))
# Flash cannot alter the gear, wave, labels or values.
flash=[]
for i in range(70,77):
 ys,xs=np.where(np.any(arrays[i]!=arrays[i+1],axis=2))
 assert len(xs) and xs.min()>=215 and xs.max()<229 and ys.min()>=1 and ys.max()<8
 flash.append(int(len(xs)))
# Exactly300ms stays fresh;301ms withdraws gear and performance numbers.
assert np.array_equal(arrays[78],arrays[79])
assert not np.array_equal(arrays[79],arrays[80])
assert np.array_equal(arrays[78],arrays[81])
assert np.all(arrays[83][:,:,:3]==0)
assert np.array_equal(arrays[81],arrays[84])
# All lower readouts retain two dark rows below and clear cell edges.
for im in arrays:
 assert np.all(im[34:,:,:3]==0)
 for x in (0,55,59,112,116,169,173,229):assert np.all(im[19:34,x,:3]==0)
selected=[0,12,23,36,47,48,49,50,55,56,57,59,66,67,68,69,70,71,79,80,81,82,83,84]
sheet=Image.new('RGB',(940, len(selected)//2*100),(12,12,12));draw=ImageDraw.Draw(sheet)
for n,i in enumerate(selected):
 x=(n%2)*470;y=(n//2)*100
 draw.text((x+5,y+2),f"SIM {i:02}: RPM {rows[i]['rpm']} / gear {rows[i]['gear']}",fill='white')
 sheet.paste(frames[i].convert('RGB').resize((460,72),Image.Resampling.NEAREST),(x+5,y+20))
sheet.save(d/'readability.png')
frames[0].convert('RGB').resize((920,144),Image.Resampling.NEAREST).save(d/'motion.gif',save_all=True,append_images=[im.convert('RGB').resize((920,144),Image.Resampling.NEAREST) for im in frames[1:]],duration=125,loop=0,disposal=2)
cost=sorted(float(r['render_us']) for r in rows)
result=dict(frames=85,synthetic=True,monotonic_sweep=True,flash_isolated=True,freshness_boundary_and_recovery=True,blank_frame_and_recovery=True,readout_margins=True,render_us=dict(median=statistics.median(cost),p95=cost[int(.95*(len(cost)-1))],maximum=max(cost)),limits='Host rendering cost only, not acquisition/transport/optical refresh. Synthetic boost and gear. Visual readability still requires windshield confirmation.')
(d/'review.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
