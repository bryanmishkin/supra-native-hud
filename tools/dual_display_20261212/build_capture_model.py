#!/usr/bin/env python3
"""Build a private QEMU peripheral experiment; never change receiver binaries.

Reuses the retained build's compile/link commands and immutable objects, replaces
only the minidig/minikss observation objects, and writes all outputs into a new
directory. SUPRA_MIPI_LINK opts into the native-controlled MIPI source gate;
without it the prior peripheral behavior is retained as a comparison control.
"""
import argparse, difflib, hashlib, json, shlex, shutil, subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--workspace',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--base-build',type=Path,help='Already built matching QEMU source tree; permits native-host control without replacing the retained Intel build')
p.add_argument('--atomic-edge-hold',action='store_true',help='Test deferring both mapped GPIO level and interrupt together while the previous edge is pending')
p.add_argument('--persistent-request-hold',action='store_true',help='Preserve the existing 300 us request-level hold across wake-pipe callbacks, not only timer callbacks')
p.add_argument('--edge-only-ready',action='store_true',help='Do not count repeated writes of an unchanged ready level as an acknowledgment edge')
p.add_argument('--changed-pin-events',action='store_true',help='Emit the initial GPIO level and real changes only; preserve every transition and SPI exchange while reducing redundant host IPC')
p.add_argument('--separate-link-completions',action='store_true',help='Isolated control: defer ready edges in a bounded FIFO without blocking later SPI completion records')
p.add_argument('--spi-reset-contract',action='store_true',help='Isolated control: retained upstream QEMU SPI soft reset and disabled register-write semantics')
p.add_argument('--spi-disabled-transfer',action='store_true',help='Isolated control: disabled slave does not receive or raise completion; preserve existing idle response bytes')
p.add_argument('--spi-lifecycle-observer',action='store_true',help='Optional read-only peripheral reset, disabled-write and transfer-anomaly observation')
p.add_argument('--fp-external-irq',action='store_true',help='Model native external-interrupt enable set/clear aliases and mask propagation')
p.add_argument('--fp-ready-observer',action='store_true',help='Bounded read-only FP external interrupt configuration/delivery observer')
p.add_argument('--link-receive-event',action='store_true',help='External SPI RX sets the same received-event latch as the existing local-device path; preserve deadline and mask')
p.add_argument('--independent-request-wire',action='store_true',help='Deliver real request GPIO records without waiting for the response-ready edge; preserve SPI pacing')
p.add_argument('--request-edge-hold',action='store_true',help='Preserve each queued GP request level until its native GPIO interrupt is acknowledged')
p.add_argument('--link-power-snapshot',action='store_true',help='Initialize the GP from current wire level; handle pre-power SPI with the disabled-controller response')
p.add_argument('--startup-spi-observer',action='store_true',help='Bounded read-only SPI register/event observation; diagnostic runs only')
p.add_argument('--csi-buffer-contract',action='store_true',help='CSI0 consumes only a ready buffer, writes its selected address before EOF, and honors GPR ready-clear controls; other DMA channels are unchanged')
a=p.parse_args();root=a.workspace.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
q=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3';build=a.base_build.resolve() if a.base_build else q/'build-x86'
original=q/'hw/arm/minidig.c';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(original)=='fff5537c5ba837da50d7c5d044d9cf508bdf0dd3fe9b9f49659173f486f2035a'
before={str(f):sha(f) for f in (original,build/'qemu-system-arm',build/'libsystem_arm.a.p/hw_arm_minidig.c.o')}
s=original.read_text()
ready_decl='static int64_t link_rdy_ns, link_gap; static int link_rdypin = -1;'
assert s.count(ready_decl)==1
s=s.replace(ready_decl,'static int link_rdylevel = -1;\n'+ready_decl)
ready_body='''    if (n == link_rdypin) { link_rdy_ns = qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL); if (link_waitrdy) { link_waitrdy = 0; timer_mod_ns(s->link, link_rdy_ns + link_gap); } }'''
assert s.count(ready_body)==1
ready_replacement='''    if (n == link_rdypin) {
        int changed = level != link_rdylevel;
        if (link_waitrdy && !changed && getenv("SUPRA_SPI_READY_LOG")) {
            static FILE *f; static unsigned count;
            if (!f) { f=fopen(getenv("SUPRA_SPI_READY_LOG"),"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
            if (++count<=20000) fprintf(f,"{\\"kind\\":\\"same-level-while-waiting\\",\\"ns\\":%lld,\\"level\\":%d,\\"exchange_ns\\":%lld}\\n",(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),level,(long long)link_x_ns);
            else if(count==20001) fprintf(f,"{\\"truncated\\":true}\\n");
        }
        if (READY_EDGE_CONDITION) {
            link_rdy_ns=qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL);
            if (link_waitrdy) { link_waitrdy=0; timer_mod_ns(s->link,link_rdy_ns+link_gap); }
        }
        link_rdylevel=level;
    }'''.replace('READY_EDGE_CONDITION','changed' if a.edge_only_ready else '1')
s=s.replace(ready_body,ready_replacement)
if a.changed_pin_events:
    output='    if (s->link_out) { fprintf(s->link_out, "%" PRId64 " p %d.%d %d\\n",'
    assert s.count(output)==1
    s=s.replace(output,'''    if (s->link_out && n >= 0 && n < 2048) {
        /* A wire carries a level, not repeated writes of that level. Keep
         * first publication (including zero) and every actual transition.
         * Ready bookkeeping above still runs; SPI records are untouched. */
        static unsigned char seen[2048], levels[2048];
        if (seen[n] && levels[n] == level) return;
        seen[n]=1; levels[n]=level;
    }
'''+output)
request_decl='static int64_t link_x_ns; static int link_waitrdy;'
assert s.count(request_decl)==1
s=s.replace(request_decl,request_decl+'\nstatic int64_t link_request_not_before;')
request_entry='    if (s->link_in) {\n        clearerr(s->link_in); fseek(s->link_in, s->link_pos, SEEK_SET);'
assert s.count(request_entry)==1
if a.persistent_request_hold:
 s=s.replace(request_entry,'''    if (fast && qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) < link_request_not_before) {
        timer_mod_ns(s->link, link_request_not_before); return;
    }
'''+request_entry)
request_write="if (line[0] == 'g') { qemu_set_irq(s->req, atoi(line + 1));"
assert s.count(request_write)==1
request_extra='''
                if (getenv("SUPRA_LINK_REQUEST_LOG")) {
                    static FILE *f; static unsigned count;
                    if (!f) { f=fopen(getenv("SUPRA_LINK_REQUEST_LOG"),"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
                    if (++count<=20000) fprintf(f,"{\\"ns\\":%lld,\\"level\\":%d}\\n",(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),atoi(line+1));
                    else if(count==20001) fprintf(f,"{\\"truncated\\":true}\\n");
                }
'''
if a.persistent_request_hold:request_extra+='                if (fast) link_request_not_before=qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL)+300000;\n'
s=s.replace(request_write,request_write+request_extra)
helper='''/* Isolated capture qualification. No receiver addresses or guest state writes. */
static int capture_source_on(void)
{
    const char *path = getenv("SUPRA_MIPI_LINK");
    if (!path) return 1; /* Original peripheral model, explicit control. */
    gchar *d = NULL; gsize n = 0;
    int on = g_file_get_contents(path, &d, &n, NULL) && n == 2 && d[0] == '1' && d[1] == '\\n';
    g_free(d); return on;
}
static void capture_observe(struct Ipu *u, const char *kind, unsigned a, unsigned v)
{
    static FILE *f; static unsigned records; const char *path = getenv("SUPRA_CAPTURE_REG_LOG");
    if (!path) return;
    if (!f) { f = fopen(path, "wx"); if (!f) abort(); setvbuf(f, NULL, _IOLBF, 0); }
    if (++records > 30000) { if (records == 30001) fprintf(f, "{\\"truncated\\":true}\\n"); return; }
    fprintf(f, "{\\"kind\\":\\"%s\\",\\"unit\\":\\"%s\\",\\"ns\\":%lld,\\"offset\\":%u,\\"value\\":%u,\\"pc\\":%u,\\"csi\\":%u,\\"dma\\":%u,\\"db\\":%u,\\"ready0\\":%u,\\"ready1\\":%u}\\n",
        kind,u->name,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),a,v,cur_pc(),u->r[0],u->r[0x8004>>2],u->r[0x150>>2],u->r[0x268>>2],u->r[0x270>>2]);
}
'''
assert s.count('static void ipu_frame(void *o)')==1
s=s.replace('static void ipu_frame(void *o)',helper+'static void ipu_frame(void *o)')
needle='''        uint32_t *cur = &r[(0x23C + 4 * w) >> 2], *r0 = &r[(0x268 + 4 * w) >> 2], *r1 = &r[(0x270 + 4 * w) >> 2];'''
assert s.count(needle)==1
s=s.replace(needle,needle+'''
        if (!w && (en & 1)) {
            capture_observe(u, "capture-tick", 0, en);
            /* CSI0 frame events require the upstream native MIPI output.
             * Never gate display DMA channels or change receiver activity state. */
            if (getenv("SUPRA_MIPI_LINK") && (!(r[0] & 1) || !capture_source_on())) en &= ~1u;
        }''')
needle='''if ((u->cap || u->caplive) && (r[0] & 1) && (r[0x8004 >> 2] & 1)) { ipu_capture(u); }'''
assert s.count(needle)==1
s=s.replace(needle,'''if ((u->cap || u->caplive) && (r[0] & 1) && (r[0x8004 >> 2] & 1) && capture_source_on()) { ipu_capture(u); }''')
needle='''    struct Ipu *u = o;
    LOG(u->s, "%s: write %06x = %08x (pc %08x)\\n", u->name, (unsigned)a, (unsigned)v, cur_pc());'''
assert s.count(needle)==1
s=s.replace(needle,needle+'''
    if ((!strcmp(u->name,"ipu1")) && (a == 0 || a == 0x8004 || a == 0x150 || a == 0xe4 || ((a == 0x268 || a == 0x270) && (v & 1)) || a == 0x23c || a == 0x60))
        capture_observe(u, "write-before", (unsigned)a, (unsigned)v);''')
if a.csi_buffer_contract:
    needle='    uint32_t eba = (c[8] & 0x1FFFFFFF) << 3; size_t z, n;'
    assert s.count(needle)==1
    s=s.replace(needle,'''    /* CPMEM EBA0/EBA1 are 29-bit values in eight-byte units. */
    uint32_t selected=(u->r[0x150 >> 2] & u->r[0x23c >> 2] & 1);
    uint32_t eba = ((selected ? ((c[8] >> 29) | (c[9] << 3)) : c[8]) & 0x1FFFFFFF) << 3; size_t z, n;''')
    needle='''        uint32_t to1 = db & ~*cur & *r1, to0 = db & *cur & *r0;'''
    assert s.count(needle)==1
    s=s.replace(needle,'''        if (!w) {
            /* CSI0 is an input DMA, not a free-running display channel.
             * Complete one frame only with the selected ready buffer.
             * Preserve an already pending IRQ until the guest acknowledges it. */
            if (!(r[0] & 1)) en &= ~1u;
            if (en & 1) {
                uint32_t selected=(db & *cur & 1), ready=selected ? *r1 : *r0;
                /* Native single-buffer CSI is source-triggered: retained
                 * driver never sets BUF0_RDY_0. Do not impose a software
                 * producer trigger on that hardware input flow. */
                if (!(db & 1) || (ready & 1)) {
                    if (u->cap || u->caplive) ipu_capture(u);
                    if (db & 1) { if (selected) *r1 &= ~1u; else *r0 &= ~1u; }
                    if (db & 1) *cur ^= 1;
                    capture_observe(u,"capture-complete",0,selected);
                } else en &= ~1u;
            }
            db &= ~1u; /* CSI0 toggled above, after writing its current buffer. */
        }
'''+needle)
    needle='''    if ((u->cap || u->caplive) && (r[0] & 1) && (r[0x8004 >> 2] & 1) && capture_source_on()) { ipu_capture(u); }'''
    assert s.count(needle)==1;s=s.replace(needle,'    /* CSI0 writes are performed before its EOF above. */')
    needle='''    if (a >= 0x268 && a < 0x288) { u->r[a >> 2] |= v; return; }'''
    assert s.count(needle)==1
    s=s.replace(needle,'''    if (a >= 0x268 && a < 0x288) {
        unsigned index=(a-0x268)/4, bit=index<4 ? 28+index : 24+index-4;
        if (u->r[0xe4 >> 2] & (1u << bit)) u->r[a >> 2] &= ~(uint32_t)v;
        else u->r[a >> 2] |= v;
        return;
    }''')
if a.spi_reset_contract:
    from spi_reset_contract import transform as spi_transform
    s=spi_transform(s)
if a.spi_disabled_transfer:
    from spi_reset_contract import gate_disabled_exchange
    s=gate_disabled_exchange(s)
if a.spi_lifecycle_observer:
    from spi_lifecycle_observer import transform as spi_observer
    s=spi_observer(s)
if a.independent_request_wire:
    from request_wire_delivery import transform as request_wire
    s=request_wire(s)
if a.request_edge_hold:
    from request_edge_hold import transform as request_hold
    s=request_hold(s)
if a.link_power_snapshot:
    from link_power_snapshot import transform as power_snapshot
    s=power_snapshot(s)
if a.startup_spi_observer:
    from spi_progress_observer import gp
    s=gp(s)
source=out/'minidig.c';source.write_text(s)
(out/'peripheral.patch').write_text(''.join(difflib.unified_diff(original.read_text().splitlines(True),s.splitlines(True),fromfile='original/minidig.c',tofile='experiment/minidig.c')))
shutil.copy2(__file__,out/Path(__file__).name)
ninja=root/'work/analysis-venv/bin/ninja';obj=out/'minidig.o';binary=out/'qemu-system-arm'
koriginal=q/'hw/arm/minikss.c';ks=koriginal.read_text()
assert sha(koriginal)=='23a7b6d60e1c8125b6b87a722392749b820cf2b8ac674aa469a9f51f93b002db'
before.update({str(f):sha(f) for f in (koriginal,build/'libsystem_arm.a.p/hw_arm_minikss.c.o')})
kedge='''                    if (port * 256 + pin == s->link.rdy && lv != s->link.rdylv && getenv("MINIKSS_LINKEDGE") && getenv("MINIKSS_LINKHOLD")'''
assert ks.count(kedge)==1
ks=ks.replace(kedge,'''                    if (port * 256 + pin == s->link.rdy && lv != s->link.rdylv && getenv("SUPRA_LINK_EDGE_LOG")) {
                        static FILE *f; static unsigned count, attempts, pending_count;
                        unsigned bit = getenv("MINIKSS_RDYBIT") ? atoi(getenv("MINIKSS_RDYBIT")) : 5;
                        unsigned pending = reg32(s,0xB062000Cu) >> bit & 1;
                        attempts++; pending_count += pending;
                        if (!f) { f=fopen(getenv("SUPRA_LINK_EDGE_LOG"),"wx"); if (!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
                        if (pending || attempts % 1000 == 0) {
                            struct timespec ht; clock_gettime(CLOCK_MONOTONIC,&ht);
                            if (++count<=20000) fprintf(f,"{\\"kind\\":\\"ready-edge-attempt\\",\\"host_ns\\":%lld,\\"fp_ns\\":%lld,\\"gp_ms\\":%ld,\\"offset\\":%ld,\\"level\\":%d,\\"pending\\":%u,\\"attempts\\":%u,\\"pending_attempts\\":%u,\\"waiting\\":%d}\\n",(long long)ht.tv_sec*1000000000+ht.tv_nsec,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),ms,before,lv,pending,attempts,pending_count,s->link.wait);
                            else if(count==20001) fprintf(f,"{\\"truncated\\":true}\\n");
                        }
                    }
''' + kedge)
if a.atomic_edge_hold:
    # The existing i8 hold was after PINMAP/RDYPIN writes. Supra uses PINMAP,
    # so a held edge still exposed its future level before its interrupt.
    # Defer the complete modeled input event, with no receiver-state override.
    start=ks.index('                    if (port * 256 + pin == s->link.rdy && lv != s->link.rdylv && getenv("SUPRA_LINK_EDGE_LOG"))')
    end=ks.index('                    if (port * 256 + pin == s->link.rdy && lv != s->link.rdylv) { int rb',start)
    block=ks[start:end];ks=ks[:start]+ks[end:]
    needle='                    if (getenv("MINIKSS_PINMAP"))'
    assert ks.count(needle)==1
    ks=ks.replace(needle,block+needle)
kneedle='''                if (r) { *r = s->gdc.val; }'''
assert ks.count(kneedle)==1
ks=ks.replace(kneedle,kneedle+'''
                /* Original KSS MIPI start/stop sequences write this register:
                 * 80 -> 81 starts; 0 -> 60000 stops/resets. Bridge only this
                 * modeled hardware signal; no guest pointers or native calls. */
                if (s->gdc.addr == 0x04D008 && getenv("SUPRA_MIPI_LINK")) {
                    const char *gate = s->gdc.val == 0x81 ? "1\\n" : "0\\n";
                    if (!g_file_set_contents(getenv("SUPRA_MIPI_LINK"),gate,2,NULL)) abort();
                }
                if (getenv("SUPRA_GDC_LOG")) {
                    static FILE *f; static unsigned count;
                    if (!f) { f=fopen(getenv("SUPRA_GDC_LOG"),"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
                    struct timespec ht; clock_gettime(CLOCK_MONOTONIC,&ht);
                    if (++count<=20000) fprintf(f,"{\\"kind\\":\\"gdc-write\\",\\"ns\\":%lld,\\"host_ns\\":%lld,\\"address\\":%u,\\"value\\":%u,\\"pc\\":%u}\\n",(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),(long long)ht.tv_sec*1000000000+ht.tv_nsec,s->gdc.addr,s->gdc.val,(unsigned)(current_cpu?current_cpu->cc->get_pc(current_cpu):0));
                    else if(count==20001) fprintf(f,"{\\"truncated\\":true}\\n");
                }''')
# Read observation is separate from write/source-gate behavior. It never changes
# register values and permits correlation of a delayed native stop with polling.
read_point='            if (s->log) { qemu_log("kss: display chip read %06x = %x\\n", s->gdc.addr, s->gdc.val); }'
assert ks.count(read_point)==1
read_log=r'''
            if (getenv("SUPRA_GDC_READ_LOG")) {
                static FILE *f; static unsigned count; struct timespec ht; clock_gettime(CLOCK_MONOTONIC,&ht);
                if (!f) { f=fopen(getenv("SUPRA_GDC_READ_LOG"),"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
                if (++count<=30000) fprintf(f,"{\"kind\":\"gdc-read\",\"ns\":%lld,\"host_ns\":%lld,\"address\":%u,\"value\":%u}\n",(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),(long long)ht.tv_sec*1000000000+ht.tv_nsec,s->gdc.addr,s->gdc.val);
                else if(count==30001) fprintf(f,"{\"truncated\":true}\n");
            }
'''
ks=ks.replace(read_point,read_log+read_point)
if a.separate_link_completions:
    assert a.atomic_edge_hold, 'Separate completion control requires the atomic edge-hold model'
    from link_completion_queue import transform
    ks=transform(ks)
if a.link_receive_event:
    from link_receive_event import transform as receive_transform
    ks=receive_transform(ks)
if a.fp_external_irq:
    from fp_external_irq import transform as external_irq
    ks=external_irq(ks)
if a.fp_ready_observer:
    from fp_ready_observer import transform as ready_observer
    ks=ready_observer(ks)
if a.startup_spi_observer:
    from spi_progress_observer import fp
    ks=fp(ks)
ksource=out/'minikss.c';ksource.write_text(ks);kobj=out/'minikss.o'
(out/'display-chip-observation.patch').write_text(''.join(difflib.unified_diff(koriginal.read_text().splitlines(True),ks.splitlines(True),fromfile='original/minikss.c',tofile='experiment/minikss.c')))
commands=[]
for target in ('libsystem_arm.a.p/hw_arm_minidig.c.o','libsystem_arm.a.p/hw_arm_minikss.c.o','qemu-system-arm-unsigned'):
    lines=subprocess.check_output([str(ninja),'-t','commands',target],cwd=build,text=True).splitlines()
    cmd=shlex.split(lines[-1])
    if target.endswith('.o'):
        chosen,objectfile=(ksource,kobj) if 'minikss' in target else (source,obj)
        source_args=[i for i,x in enumerate(cmd) if x.endswith('/hw/arm/'+chosen.name) and (build/x).resolve()==(q/'hw/arm'/chosen.name).resolve()]
        assert len(source_args)==1, 'Expected one exact original peripheral source argument'
        cmd[source_args[0]]=str(chosen)
        cmd=[str(objectfile) if x==target else str(objectfile.with_suffix('.d')) if x==target+'.d' else x for x in cmd]
    else:
        cmd=[str(obj) if x=='libsystem_arm.a.p/hw_arm_minidig.c.o' else str(kobj) if x=='libsystem_arm.a.p/hw_arm_minikss.c.o' else str(binary) if x=='qemu-system-arm-unsigned' else x for x in cmd]
    assert cmd[cmd.index('-o')+1] in (str(obj),str(kobj),str(binary)),cmd[:5]
    commands.append(cmd)
    with (out/(str(len(commands))+'.stdout')).open('w') as stdout,(out/(str(len(commands))+'.stderr')).open('w') as stderr:
        r=subprocess.run(cmd,cwd=build,stdout=stdout,stderr=stderr)
    (out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n');r.check_returncode()
sign=['codesign','--force','--sign','-']
entitlements=subprocess.run(['codesign','-d','--entitlements',':-',str(build/'qemu-system-arm')],capture_output=True)
if entitlements.returncode==0 and entitlements.stdout.strip():
    # Native Apple Silicon TCG needs the same JIT entitlement as its base
    # build. Retain that existing local executable contract, not broader rights.
    entitlement_file=out/'base-entitlements.plist';entitlement_file.write_bytes(entitlements.stdout)
    sign+=['--entitlements',str(entitlement_file)]
subprocess.run(sign+[str(binary)],check=True,capture_output=True)
assert all(sha(Path(f))==h for f,h in before.items())
(out/'identity.json').write_text(json.dumps(dict(originals_unchanged=before,source_sha256=sha(source),
    sources={f.name:sha(f) for f in (source,ksource)},objects={f.name:sha(f) for f in (obj,kobj)},
    qemu_sha256=sha(binary),host_binary_format=subprocess.check_output(['file',str(binary)],text=True).strip(),base_build=str(build),scope=__doc__,atomic_edge_hold=a.atomic_edge_hold,persistent_request_hold=a.persistent_request_hold,edge_only_ready=a.edge_only_ready,changed_pin_events=a.changed_pin_events,separate_link_completions=a.separate_link_completions,csi_buffer_contract=a.csi_buffer_contract,spi_reset_contract=a.spi_reset_contract,spi_disabled_transfer=a.spi_disabled_transfer,spi_lifecycle_observer=a.spi_lifecycle_observer,link_receive_event=a.link_receive_event,fp_ready_observer=a.fp_ready_observer,fp_external_irq=a.fp_external_irq,request_edge_hold=a.request_edge_hold,link_power_snapshot=a.link_power_snapshot,startup_spi_observer=a.startup_spi_observer,independent_request_wire=a.independent_request_wire,receiver_changes=False),indent=2)+'\n')
print(binary)
