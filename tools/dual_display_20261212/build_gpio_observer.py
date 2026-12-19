#!/usr/bin/env python3
"""Build a private read-only GPIO access observer over the retained clock build."""
import argparse,hashlib,json,shlex,subprocess,difflib
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('workspace','clock','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();root=a.workspace.resolve();base=a.clock.resolve();out=a.output.resolve();out.mkdir(exist_ok=False)
q=root/'outputs/hud-full-emulator-008/tools/qemu-11.1.3'
build=root/'outputs/dual-display-20261212/emulator-native-host-01/qemu-build'
original=q/'hw/gpio/imx_gpio.c';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
before={str(f):sha(f) for f in (original,base/'qemu-system-arm')}
s=original.read_text();s=s.replace('#include "trace.h"','#include "trace.h"\n#include "hw/core/cpu.h"')
helper=r'''
static void supra_gpio_observe(IMXGPIOState *s,const char *kind,uint32_t reg,uint32_t val)
{
    const char *path=getenv("SUPRA_GPIO_ACCESS_LOG");static FILE *f;static unsigned count;
    if(!path||!strstr(DEVICE(s)->canonical_path,"/gpio1"))return;
    if(!f){f=fopen(path,"wx");if(!f)abort();setvbuf(f,NULL,_IOLBF,0);}
    if(++count>30000){if(count==30001)fprintf(f,"{\"truncated\":true}\n");return;}
    struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);
    fprintf(f,"{\"kind\":\"%s\",\"host_ns\":%llu,\"pc\":%llu,\"register\":%u,\"value\":%u,\"isr\":%u,\"imr\":%u,\"psr\":%u}\n",kind,(unsigned long long)t.tv_sec*1000000000+t.tv_nsec,(unsigned long long)(current_cpu?current_cpu->cc->get_pc(current_cpu):0),reg,val,s->isr,s->imr,s->psr);
}
'''
mark='static uint64_t imx_gpio_read(';assert s.count(mark)==1;s=s.replace(mark,helper+'\n'+mark)
mark='    trace_imx_gpio_read(DEVICE(s)->canonical_path, imx_gpio_reg_name(offset),';assert s.count(mark)==1;s=s.replace(mark,'    supra_gpio_observe(s,"read",offset,reg_value);\n'+mark)
mark='    trace_imx_gpio_write(DEVICE(s)->canonical_path, imx_gpio_reg_name(offset),';assert s.count(mark)==1;s=s.replace(mark,'    supra_gpio_observe(s,"write",offset,value);\n'+mark)
source=out/'imx_gpio.c';source.write_text(s);(out/'gpio.patch').write_text(''.join(difflib.unified_diff(original.read_text().splitlines(True),s.splitlines(True))))
target='libsystem.a.p/hw_gpio_imx_gpio.c.o';obj=out/'imx_gpio.o'
cmd=shlex.split(subprocess.check_output([str(root/'work/analysis-venv/bin/ninja'),'-t','commands',target],cwd=build,text=True).splitlines()[-1])
cmd=[str(source) if x.endswith('/hw/gpio/imx_gpio.c') else str(obj) if x==target else str(obj)+'.d' if x==target+'.d' else x for x in cmd];cmd+=['-iquote',str(original.parent)];commands=[cmd]
with (out/'compile.log').open('w')as f:subprocess.run(cmd,cwd=build,stdout=f,stderr=subprocess.STDOUT,check=True)
cmd=[x for x in json.loads((base/'commands.json').read_text()) if str(base/'qemu-system-arm') in x and '-o' in x][-1]
assert target in cmd
binary=out/'qemu-system-arm';cmd=[str(obj) if x==target else str(binary) if x==str(base/'qemu-system-arm') else x for x in cmd];commands.append(cmd)
with (out/'link.log').open('w')as f:subprocess.run(cmd,cwd=build,stdout=f,stderr=subprocess.STDOUT,check=True)
subprocess.run(['codesign','--force','--sign','-',str(binary)],capture_output=True,check=True)
assert all(sha(Path(f))==v for f,v in before.items())
(out/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
(out/'identity.json').write_text(json.dumps(dict(originals_unchanged=before,qemu_sha256=sha(binary),source_sha256=sha(source),scope=__doc__,native_changes=False),indent=2)+'\n');print(binary)
