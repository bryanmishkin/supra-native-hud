#!/usr/bin/env python3
"""Quantitative measurement of existing narrow-tail photographs.
Coordinates are manually digitized from EXIF-oriented 619x1100 review copies.
No physical HUD raster resolution, absolute field-of-view, clipping limit, or
new drawing authorization inferred. Original photos remain private.
"""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageDraw
ANNOTATIONS={
 'IMG_2005.JPG':{'primary':[[110,537],[420,544],[420,616],[109,612]],'tail':[[448,545],[578,546],[577,617],[447,617]],'rail':[[571,547],[577,546],[577,617],[570,616]]},
 'IMG_2006.JPG':{'primary':[[63,499],[373,506],[372,578],[62,574]],'tail':[[401,507],[530,508],[529,579],[400,578]],'rail':[[523,508],[530,508],[529,579],[522,579]]}}

def metrics(q):
    p,t,r=[np.array(q[x],dtype=float) for x in ('primary','tail','rail')]
    def edges(x):return (np.linalg.norm(x[1]-x[0])+np.linalg.norm(x[2]-x[3]))/2,(np.linalg.norm(x[3]-x[0])+np.linalg.norm(x[2]-x[1]))/2
    pw,ph=edges(p);tw,th=edges(t);rw,rh=edges(r)
    axis=(p[1]-p[0])+(p[2]-p[3]);axis/=np.linalg.norm(axis)
    gap=np.dot((t[0]+t[3]-p[1]-p[2])/2,axis)
    # Approximate gap and scale in primary-equivalent source columns. Nominal
    # full primary size 150 and tail size 64 refer to bitmap inputs, not HUD px.
    return {'primary_photo_width_px':float(pw),'primary_photo_height_px':float(ph),'tail_photo_width_px':float(tw),'tail_photo_height_px':float(th),'tail_to_primary_width_ratio':float(tw/pw),'nominal_source_width_ratio':64/150,'tail_to_primary_height_ratio':float(th/ph),'gap_photo_px':float(gap),'gap_primary_equivalent_columns':float(gap*150/pw),'tail_primary_equivalent_columns':float(tw*150/pw),'rail_photo_width_px':float(rw),'rail_to_tail_ratio':float(rw/tw)}

def sensitivity(q):
    rng=np.random.default_rng(20261125);keys=list(q);base=np.array([q[k] for k in keys],dtype=float);rows=[]
    for _ in range(3000):
        a=base+rng.uniform(-2,2,base.shape);rows.append(metrics(dict(zip(keys,a))))
    fields=('tail_to_primary_width_ratio','tail_to_primary_height_ratio','gap_primary_equivalent_columns','tail_primary_equivalent_columns')
    return {k:[float(np.min([r[k] for r in rows])),float(np.max([r[k] for r in rows]))] for k in fields}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(exist_ok=False)
    with zipfile.ZipFile(a.archive) as z:
        manifest={r['name']:r for r in json.loads(z.read('photo-manifest.json'))}
        rows=[]
        for name,q in ANNOTATIONS.items():
            raw=z.read('photos/'+name);h=hashlib.sha256(raw).hexdigest();assert h==manifest[name]['sha256'] and len(raw)==manifest[name]['bytes']
            im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw)));size=im.size;im.thumbnail((1500,1100));assert im.size==(619,1100),im.size
            m=metrics(q);s=sensitivity(q)
            assert m['gap_photo_px']>0 and abs(m['tail_to_primary_width_ratio']-64/150)<0.03
            # Only show the measured area in derived evidence, not original scene.
            draw=ImageDraw.Draw(im)
            for label,points,color in [('primary',q['primary'],'white'),('tail',q['tail'],'white'),('rail',q['rail'],'magenta')]:
                pts=[tuple(x) for x in points];draw.line(pts+[pts[0]],fill=color,width=1)
                for x,y in pts:draw.ellipse((x-2,y-2,x+2,y+2),outline=color)
            lo=np.min(np.array(q['primary']+q['tail']),axis=0)-12;hi=np.max(np.array(q['primary']+q['tail']),axis=0)+12
            im.crop((int(lo[0]),int(lo[1]),int(hi[0])+1,int(hi[1])+1)).save(a.output/(Path(name).stem+'-measurement.png'))
            rows.append({'photo':name,'original_sha256':h,'original_oriented_size':size,'review_size':im.size,'manual_points':q,'metrics':m,'manual_point_jitter_sensitivity_min_max':s})
    result={'rows':rows,'source_images':[[150,36],[64,36]],'limitation':'Manual corner estimates on review copies with independent +/-2 photo-pixel jitter sensitivity. Jitter extrema are not confidence intervals or total measurement error. Camera perspective, HUD warping, blur, flare, cropping and manual annotation create unquantified systematics. Ratios and gap equivalents are apparent photo geometry, not native raster or physical width. Both photos are same prior live 64-pixel-tail experiment, not independent width trials. No 68-pixel physical result. No video or flicker measurement.'}
    (a.output/'photo-measurements.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in rows:print(r['photo'],json.dumps(r['metrics']),json.dumps(r['manual_point_jitter_sensitivity_min_max']))
if __name__=='__main__':main()
