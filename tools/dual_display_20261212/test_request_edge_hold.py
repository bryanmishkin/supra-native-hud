#!/usr/bin/env python3
"""Execute generated GP link_step; IRQ/SPI/timer boundaries are explicit fixtures."""
import argparse, hashlib, json, subprocess
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
for n in ('source','output'): p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args(); a.output.mkdir(exist_ok=False)
text=a.source.read_text()
start=text.index('static void link_step(void *o)\n{')
end=text.index('static const MemoryRegionOps spi_ops',start)
body=text[start:end]
guard_start=body.index('            /* Preserve the current wire level')
guard_end=body.index('            s->link_pos = ftell(s->link_in);',guard_start)
control=body[:guard_start]+body[guard_end:]
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
#include <assert.h>
#define QEMU_CLOCK_VIRTUAL 0
struct Spi {int unused;};
typedef struct {uint32_t isr,imr;} IMXGPIOState;
typedef struct {FILE*link_in,*link_out;long link_pos;void*req,*link;
 unsigned link_req_port,link_req_pin;struct {IMXGPIOState gpio[7];}soc;struct Spi spi[5];} MiniDig;
static int64_t now=1000000000,link_x_ns,link_rdy_ns;
static int64_t link_gap=200000,link_request_not_before;
static int link_waitrdy,levels[16],nlevels,exchanges;
static MiniDig *active;
static int64_t qemu_clock_get_ns(int x){return now;}
static int64_t qemu_clock_get_ms(int x){return now/1000000;}
static void timer_mod_ns(void*t,int64_t n){}
static void timer_mod(void*t,int64_t n){}
static void qemu_set_irq(void*p,int v){assert(nlevels<16);levels[nlevels++]=v;active->soc.gpio[0].isr|=16;}
static void link_wake(void){}
static void spi_exchange(struct Spi*p,const uint8_t*in,uint8_t*out,int n){exchanges++;memset(out,0,(n+3)&~3);}
'''
suffix=r'''
int main(void){
 setenv("MINIDIG_LINKFAST","1",1);MiniDig s={0};active=&s;s.link_req_pin=4;
 s.link_in=tmpfile();s.link_out=tmpfile();assert(s.link_in&&s.link_out);s.soc.gpio[0].imr=16;
 fputs("g 1\ng 0\ng 1\ng 0\nx 12 34 56 78\n",s.link_in);fflush(s.link_in);rewind(s.link_in);
 link_step(&s);assert(nlevels==1&&levels[0]==1&&s.link_pos==4);
 now+=400000;link_step(&s);int held=nlevels==1;
 if(held){
  assert(s.link_pos==4&&s.soc.gpio[0].isr==16&&exchanges==0);
  now+=10000000;link_step(&s);assert(nlevels==1&&s.link_pos==4);
  /* Only an explicit native acknowledgement fixture releases the next edge. */
  s.soc.gpio[0].isr=0;link_step(&s);assert(nlevels==2&&levels[1]==0&&s.link_pos==8);
  /* A masked pending bit is not an outstanding delivered interrupt. */
  s.soc.gpio[0].imr=0;now+=400000;link_step(&s);assert(nlevels==3&&levels[2]==1);
  /* An unrelated pending pin does not block this wire. */
  s.soc.gpio[0].imr=0xffffffff;s.soc.gpio[0].isr=32;now+=400000;link_step(&s);
  assert(nlevels==4&&levels[3]==0);
  /* Request IRQ status does not create or gate a SPI response. */
  link_waitrdy=1;link_x_ns=now;now+=400000;link_step(&s);assert(exchanges==0);
  link_waitrdy=0;link_rdy_ns=now;link_step(&s);assert(exchanges==0);
  now+=200000;link_step(&s);assert(exchanges==1);
 }else assert(nlevels==2&&s.link_pos==8&&s.soc.gpio[0].isr==16);
 printf("{\"pending_edge_preserved\":%s,\"native_ack_required\":%s,\"synthetic_protocol_ack\":false}\n",held?"true":"false",held?"true":"false");
 fclose(s.link_in);fclose(s.link_out);return 0;
}
'''
results={}
for label,code in [('control',control),('candidate',body)]:
 source=a.output/(label+'.c');source.write_text(prefix+code+suffix);exe=source.with_suffix('')
 cmd=['clang','-O2','-std=c11','-Wall',str(source),'-o',str(exe)]
 r=subprocess.run(cmd,capture_output=True,text=True)
 (a.output/(label+'-build.json')).write_text(json.dumps(dict(argv=cmd,returncode=r.returncode,stderr=r.stderr)));r.check_returncode()
 r=subprocess.run([str(exe.resolve())],capture_output=True,text=True)
 (a.output/(label+'.stdout')).write_text(r.stdout);(a.output/(label+'.stderr')).write_text(r.stderr);r.check_returncode()
 results[label]=json.loads(r.stdout)
assert not results['control']['pending_edge_preserved'] and results['candidate']['pending_edge_preserved']
results.update(passed=True,scope=__doc__,source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),cases=['pending IRQ hold','native ACK release','masked pin','unrelated pin','SPI pacing'])
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
