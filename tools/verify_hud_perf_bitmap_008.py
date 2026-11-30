#!/usr/bin/env python3
"""Original 408x132 perf-HUD fixtures through native 008 bitmap construction.

No network or vehicle writes. Simulated RPM; unavailable PSI. Public tools only,
private firmware required. Pixel construction/cache and cleanup are executed;
external upload, surface selection and GPU rendering are not substituted proofs.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from verify_hud_asset_package_008 import Native, make_package, NAME, WIDTH, HEIGHT, SHA


def render(variant):
    im=Image.new('RGBA',(WIDTH,HEIGHT),(0,0,0,255));d=ImageDraw.Draw(im)
    cyan=(0,70,80,255);white=(95,95,95,255);dim=(30,35,40,255)
    rpm=(4250,6200)[variant]
    for x,y,sx,sy in ((1,1,1,1),(406,1,-1,1),(1,130,1,-1),(406,130,-1,-1)):
        d.line((x,y,x+sx*9,y),fill=white,width=1);d.line((x,y,x,y+sy*9),fill=white,width=1)
    for i in range(24):
        x=15+i*16;y=29-abs(i-11.5)*1.1
        color=cyan if i<17 else (95,43,0,255) if i<21 else (95,8,0,255)
        d.polygon([(x,y+9),(x+12,y+9),(x+14,y-4),(x+2,y-4)],fill=color if i<rpm/7000*24 else dim)
    for i in range(5):d.rounded_rectangle((152+i*22,3,169+i*22,9),radius=2,fill=(95,40,0,255) if variant and i<4 else dim)
    d.text((21,46),f'{rpm:,}',font=ImageFont.load_default(size=48),fill=white)
    d.text((24,98),'RPM / SIM',font=ImageFont.load_default(size=13),fill=cyan)
    d.line((243,50,243,110),fill=dim,width=1)
    d.text((267,54),'--.-',font=ImageFont.load_default(size=40),fill=white)
    d.text((273,98),'PSI N/A',font=ImageFont.load_default(size=13),fill=cyan)
    d.text((145,117),f'PERF TEST {"AB"[variant]}',font=ImageFont.load_default(size=11),fill=white)
    return im


def verify(image,output):
    code=image.read_bytes()
    if hashlib.sha256(code).hexdigest()!=SHA:raise ValueError('Wrong exact-008 image')
    n=Native(code);manager,owner,name=0xd12a80,0x3009000,0x3003000
    n.words(0xd0e368,1);n.words(manager,0,owner,0,8,0x300a000)
    n.u.mem_write(name,NAME+b'\0')
    provider=0x29ce6c8
    n.words(provider+0x1c,0xabf634);n.words(provider+0x98,3,manager)
    cases=[]
    for variant in (0,1):
        im=render(variant);pixels=im.tobytes();package,raw,expected=make_package(variant,pixels)
        im.save(output/f'perf-{variant}.png');(output/f'perf-{variant}.rgba').write_bytes(pixels)
        (output/f'perf-{variant}.ce51').write_bytes(package)
        stream,address=0x3001000+variant*0x100,0x4000000+variant*0x100000
        n.u.mem_write(address,package);n.call(0x2fa718,stream,address)
        n.call(0x2e5bf8,manager,owner,stream);assert n.word(manager+8)==1
        handle,_=n.call(0x2e9de4,provider,name);assert handle
        assert n.word(handle+0x18)==WIDTH and n.word(handle+0x1c)==HEIGHT
        pixel_pointer=n.word(handle+0x14)
        actual=bytes(n.u.mem_read(pixel_pointer,len(pixels)));assert actual==pixels
        assert n.call(0x2e9de4,provider,name)[0]==handle
        removed,_=n.call(0x2e9dec,provider,name,1);assert removed==handle
        n.call(0x2e5c88,manager,owner,stream);assert n.word(manager+8)==0
        assert n.call(0x2e5b10,manager,3,name)==(0,0)
        assert n.call(0x2e9de4,provider,name)[0]==0
        cases.append({'variant':'AB'[variant],'bitmap_handle':hex(handle),'native_pixel_pointer':hex(pixel_pointer),
                      'dimensions':[WIDTH,HEIGHT],'rgba_sha256':hashlib.sha256(actual).hexdigest(),
                      'package_sha256':hashlib.sha256(package).hexdigest(),'cached_handle_same':True,
                      'native_cache_eviction_and_package_removal':True,'lookup_after_cleanup':0})
    assert cases[0]['rgba_sha256']!=cases[1]['rgba_sha256']
    result={'passed':True,'image_sha256':SHA,'cases':cases,'intercepts':dict(n.intercepts),
            'native_bitmap_constructor_completed':True,'native_provider_returned_bitmap':True,
            'limits':'Synthetic owner and initialized empty provider state. OS allocation/free/TLS/mutex and provider notifications intercepted as in package verifier. Native registration, parser, decompressor, constructor, provider cache, cache eviction and package removal execute. No firmware instructions patched. No external upload/select sender, GPU rasterization, physical display, warning arbitration or vehicle cleanup established. Fixtures are offline only.'}
    (output/'native-perf-bitmap-report.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);verify(a.image,a.output)
    print('PASS: perf A/B through actual 008 bitmap construction, exact pixels, cache reuse, eviction and package removal. Offline only.')
if __name__=='__main__':main()
