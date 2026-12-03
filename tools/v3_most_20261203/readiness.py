"""Bounded Jacinto readiness callback execution, without forcing the ready byte."""
import json
from unicorn.arm_const import *
from peer import fixture,BASE
from backend import block
from elf_audit import View
from native_chb import ROOT


def run():
    n=fixture();parent=n.alloc(0x1c00)
    # Same QNX CPU-capability fixture as runtime_fixture: use native userspace
    # atomic implementation rather than an unavailable kernel-assisted opcode.
    flags=n.w(0x1402fd04+8+n.w(0x1402fd58)+n.w(0x1402fd5c))
    n.word(flags,2)
    # Original NAL constructor prefix installs all real interface vtables.
    # Full NAL/service startup is not asserted by this layout fixture.
    block(n,0x42346c,0x4234d8,{UC_ARM_REG_R0:parent,UC_ARM_REG_R1:0,UC_ARM_REG_R2:0})
    assert n.w(parent+12)==0x585ef8 and n.w(0x585ef8+8)==0x4209c4
    cfg=n.alloc(0x100);n.call(0x195f98,[cfg])
    obj=n.call(0x447c18,[parent+12,cfg])
    nal_cfg=n.alloc(0x100);n.word(parent+0x42c,nal_cfg)
    n.call(0x421870,[parent,obj,0])
    tls=n.alloc(0x1000);os_tls=n.alloc(0x1000)
    n.custom[n.resolve('pthread_getspecific')]=lambda n:n.ret(tls)
    n.custom[n.resolve('__tls')]=lambda n:n.ret(os_tls)
    n.custom[n.resolve('__get_errno_ptr')]=lambda n:n.ret(os_tls+64)
    for a in [0x116a68,0x116c2c]:n.custom[a]=lambda n:n.ret()
    visited=[]
    for a in [0x448154,0x44823c,0x4482b4,0x4209c4,0x4209cc,0x41f938,
              0x4287f4,0x42988c,0x429150,0x429928,0x42895c,0x461c3c,0x461e34]:
        n.custom[a]=lambda n,a=a:visited.append(hex(a))
    failure=None
    try:n.call(0x448154,[obj,3,0,0])
    except (RuntimeError,AssertionError) as e:failure=str(e)
    after=n.w(obj+4)&255
    assert after==1 and '0x4482b4' in visited
    assert failure and '0x42990c' in failure
    # Do not send from the partially initialized state after the native fault.
    reset_failure=None
    try:n.call(0x448154,[obj,2,0,0])
    except (RuntimeError,AssertionError) as e:reset_failure=str(e)
    reset=n.w(obj+4)&255
    assert reset==0 and '0x44823c' in visited
    view=View(BASE/'bin/HUJacintoStage1')
    ranges=[(0x1963b0,0x1c),(0x42346c,0x6c),(0x448154,0x2c0),
            (0x4209c4,0x94),(0x420a84,0x50),(0x41f938,0x90),
            (0x460190,0x1b0),(0x45fdd0,0xb0),(0x42988c,0xb0),(0x42895c,0x60)]
    out=ROOT/'outputs/v3-most-rx-2026-12-03'
    (out/'jacinto-readiness-blocks.txt').write_text('\n\n'.join('\n'.join(view.dump(a,z)) for a,z in ranges)+'\n')
    report=dict(native_event_handler='0x448154',ready_event=3,ready_write='0x4482b4',
        disconnect_reset_event=2,reset_write='0x44823c',
        source_callback='0x460190 calls 0x448154(event3) at0x4602f0 after native state/status handling',
        callback_owner='NAL parent+0xc, factory0x1963b4/0x1963b8; native vtable0x585ef8 slot8 ->0x4209c4 ->0x4209cc',
        prerequisite='Event3 publishes callbacks0x2e and0x2f, sets ready, then processes NAL event3. That last phase requires parent+0x578 service owner +0x24 callback, read at0x42990c. It is zero in the prefix-only constructor fixture.',
        attempted='Native event3 dispatch with original callback interface; no ready-byte write or substituted callback',
        ready_after=after,ready_after_event2=reset,visited=visited,failure=failure,reset_failure=reset_failure,
        readiness_completed=False,
        sends=[],driver_write_reached='0x461e34' in visited,
        sender_bytes_produced=False,physical_provider_established=False,
        accommodations=['Original NAL constructor prefix only; disclosed parent/config layout',
                        'Host allocator/non-reclaiming free from existing Native fixture',
                        'Modeled thread-local storage/errno, CPU capability flag and two trace calls',
                        'Host supplies event3; upstream device response lifecycle not reproduced'],
        conclusion='Native event3 reaches its ready write but fails in subsequent NAL service initialization; this is not completed readiness. Event2 reaches reset. Create/flush send is withheld at this prerequisite; no driver bytes or physical MOST envelope claimed.',
        inputs=[dict(path=i['path'],sha256=i['sha256']) for i in n.images])
    (out/'jacinto-readiness-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))


if __name__=='__main__':run()
