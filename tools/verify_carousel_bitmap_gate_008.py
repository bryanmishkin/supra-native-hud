#!/usr/bin/env python3
"""Check exact008 Carousel content and built-in icon gates, without network IO."""
import argparse,hashlib,json
from pathlib import Path
from unicorn.arm_const import UC_ARM_REG_R0,UC_ARM_REG_PC,UC_ARM_REG_LR
from verify_hud_asset_package_008 import Native,SHA

class ContentGate(Native):
    def __init__(self,code,kind):
        super().__init__(code)
        self.kind=kind
        self.words(0x3001004,0x3002000)
        self.words(0x3002000,0x3003000)
        self.words(0x300302c,0x3004001)
    def hook(self,uc,address,size,data):
        if address==0x3004000:
            self.intercepts['synthetic_resource_type']+=1
            uc.reg_write(UC_ARM_REG_R0,self.kind)
        elif address==0x2de392:
            self.intercepts['logging']+=1
        else:return super().hook(uc,address,size,data)
        uc.reg_write(UC_ARM_REG_PC,uc.reg_read(UC_ARM_REG_LR))

def verify(path):
    code=path.read_bytes()
    if hashlib.sha256(code).hexdigest()!=SHA:raise ValueError('Requires exact008')
    rejected=[]
    for kind in (0,1,2,7,9,11,255):
        n=ContentGate(code,kind)
        result=n.call(0x2b13df,0x3001000,0x01000009,0)[0]
        assert result==0 and n.intercepts['synthetic_resource_type']==1
        rejected.append(dict(resource_type=kind,result=result,intercepts=dict(n.intercepts)))
    n=Native(code)
    custom=[0x01000000+i for i in range(10)]
    mapped=[n.call(0x23ec95,r)[0] for r in custom]
    assert mapped==[255]*10 and not n.intercepts
    control=n.call(0x23ec95,0x07000039)[0]
    assert control!=255 and not n.intercepts
    return dict(passed=True,image_sha256=SHA,content_rejections=rejected,
                custom_icon_results=mapped,built_in_control=control,car_ready=False,
                scope='Native content rejection branches with synthetic resource-type getter and intercepted logging. Text-success paths not executed. Native built-in icon mapping executes without interception. No full-area rendering, external selection, or vehicle access.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--image',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.write_text(json.dumps(verify(a.image),indent=2)+'\n');print('PASS: Carousel content rejects bitmap type; built-in icon mapper rejects custom IDs.')
