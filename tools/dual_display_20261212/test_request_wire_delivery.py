#!/usr/bin/env python3
"""Exercise actual GP link_step with explicit timer/IRQ/SPI host boundaries."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from request_wire_delivery import transform
p=argparse.ArgumentParser(description=__doc__)
for n in ('source','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False);original=a.source.read_text()
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
#include <assert.h>
#define QEMU_CLOCK_VIRTUAL 0
struct Spi {int unused;};
typedef struct {FILE*link_in,*link_out;long link_pos;void*req,*link;struct Spi spi[5];} MiniDig;
static int64_t now=1000000000,scheduled,link_x_ns=1000000000,link_rdy_ns;
static int64_t link_gap=200000,link_request_not_before;
static int link_waitrdy=1,levels[16],nlevels,exchanges;
static int64_t qemu_clock_get_ns(int x){return now;}
static int64_t qemu_clock_get_ms(int x){return now/1000000;}
static void timer_mod_ns(void*t,int64_t n){scheduled=n;}
static void timer_mod(void*t,int64_t n){scheduled=n;}
static void qemu_set_irq(void*p,int v){assert(nlevels<16);levels[nlevels++]=v;}
static void link_wake(void){}
static void spi_exchange(struct Spi*p,const uint8_t*in,uint8_t*out,int n){exchanges++;memset(out,0,(n+3)&~3);}
'''
suffix=r'''
int main(void){
 setenv("MINIDIG_LINKFAST","1",1);MiniDig s={0};s.link_in=tmpfile();s.link_out=tmpfile();assert(s.link_in&&s.link_out);
 fputs("g 1\ng 0\nx 12 34 56 78\n",s.link_in);fflush(s.link_in);rewind(s.link_in);
 link_step(&s);int independent=nlevels==1;
 if(independent){
  assert(levels[0]==1&&link_waitrdy==1&&exchanges==0);
  now+=299999;link_step(&s);assert(nlevels==1&&exchanges==0);
  now++;link_step(&s);assert(nlevels==2&&levels[1]==0&&link_waitrdy==1&&exchanges==0);
  now+=300000;link_step(&s);assert(nlevels==2&&exchanges==0);
  /* An actual ready-pin edge is the separately modeled witness; no GPIO
   * publication above manufactured this event or an SPI completion. */
  link_waitrdy=0;link_rdy_ns=now;link_step(&s);assert(exchanges==0);
  now+=200000;link_step(&s);assert(exchanges==1&&link_waitrdy==1);
 }else assert(nlevels==0&&exchanges==0&&s.link_pos==0);
 printf("{\"request_delivered_without_response\":%s,\"synthetic_ack\":false,\"spi_wait_preserved\":true,\"pulse_order_and_width_preserved\":true}\n",independent?"true":"false");
 fclose(s.link_in);fclose(s.link_out);return 0;
}
'''
results={}
for label,text in [('control',original),('candidate',transform(original))]:
 start=text.index('static void link_step(void *o)\n{');end=text.index('static const MemoryRegionOps spi_ops',start)
 src=a.output/(label+'.c');src.write_text(prefix+text[start:end]+suffix);exe=src.with_suffix('')
 cmd=['clang','-O2','-std=c11','-Wall',str(src),'-o',str(exe)];r=subprocess.run(cmd,capture_output=True,text=True)
 (a.output/(label+'-build.json')).write_text(json.dumps(dict(argv=cmd,returncode=r.returncode,stderr=r.stderr)));r.check_returncode()
 r=subprocess.run([str(exe.resolve())],capture_output=True,text=True);(a.output/(label+'.stdout')).write_text(r.stdout);(a.output/(label+'.stderr')).write_text(r.stderr);r.check_returncode();results[label]=json.loads(r.stdout)
assert not results['control']['request_delivered_without_response'] and results['candidate']['request_delivered_without_response']
results.update(passed=True,scope=__doc__,source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest());(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
