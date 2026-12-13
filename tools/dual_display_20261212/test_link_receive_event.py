#!/usr/bin/env python3
"""Execute the retained link parser, SPI interrupt and completion code.

QEMU clocks, IRQ lines and timers are explicit host fixtures. No receiver code
is executed here. Actual reply bytes must enter RX before its event can assert.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from link_receive_event import transform

p = argparse.ArgumentParser(description=__doc__)
for n in ('source', 'output'):
    p.add_argument('--' + n, type=Path, required=True)
a = p.parse_args()
a.output.mkdir(exist_ok=False)
original = a.source.read_text()

prefix = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#define QEMU_CLOCK_VIRTUAL 0
struct Spi {uint32_t rx[64];int nrx,ntx,on,n,cmd,left,len0,rxnew,stepping,u;uint32_t addr,stat,stata,tx[16];int64_t rdy;void*t,*xt;};
typedef struct {struct {FILE*in,*out;char*fin;long pos;void*t;int wait,n,nk,k[16],req,reqport,reqbit,rdy,rdylv;int64_t wait0;}link;struct Spi spi[3];int log,eepab;uint8_t reg[0xb39000];struct {int n;}gdc;} MiniKss;
static MiniKss s;static int kss_spidelay=1,kss_linku=0,kss_gdcu=1;
static int irq[256];static int64_t now=10000000000LL,scheduled;
static uint32_t ldl_le_p(const void*p){uint32_t v;memcpy(&v,p,4);return v;}
static void stl_le_p(void*p,uint32_t v){memcpy(p,&v,4);}
static uint32_t reg32(MiniKss*s,uint32_t a){return ldl_le_p(s->reg+a-0xb0000000u);}
static int64_t qemu_clock_get_ns(int x){(void)x;return now;}
static int64_t qemu_clock_get_ms(int x){return qemu_clock_get_ns(x)/1000000;}
static void irc_set(MiniKss*s,int n,int v){(void)s;irq[n]=!!v;}
static void timer_mod(void*t,int64_t ns){(void)t;scheduled=ns;}
static void timer_del(void*t){(void)t;}
static void link_wake(void){}
static void spi_run(MiniKss*s,struct Spi*p){(void)s;(void)p;}
static void kss_write(MiniKss*s,uint32_t a,uint64_t v,unsigned z){for(unsigned i=0;i<z;i++)s->reg[a-0xb0000000u+i]=v>>(8*i);}
#define qemu_log(...) ((void)0)
'''
suffix = r'''
static void input(const char*text,int n){
 if(!s.link.out){s.link.out=tmpfile();assert(s.link.out);}
 if(s.link.in)fclose(s.link.in);
 s.link.in=tmpfile();assert(s.link.in);fputs(text,s.link.in);fflush(s.link.in);rewind(s.link.in);
 s.link.pos=0;s.link.reqbit=-1;s.link.rdy=0x103;s.link.wait=1;s.link.n=n;s.link.nk=(n+3)/4;
 for(int i=0;i<s.link.nk;i++)s.link.k[i]=n<4?n:4;
 s.spi[0].on=1;s.spi[0].left=0;
}
int main(void){
 setenv("MINIKSS_LINKRAW","1",1);setenv("MINIKSS_LINKFAST","1",1);
 stl_le_p(s.reg+0xb38024,1);stl_le_p(s.reg+0xb3804c,3);
 input("10 x 01 23 45 67 89 ab cd ef 10 32 54 76 98 ba dc fe\n",16);
 link_poll(&s);
 assert(!s.link.wait&&s.spi[0].nrx==4&&s.spi[0].rx[0]==0x67452301u&&s.spi[0].rx[3]==0xfedcba98u);
 assert(!irq[49]&&s.spi[0].rdy==now+320000&&scheduled>=now);
 now+=319999;spi_irq(&s,0);assert(!irq[49]);
 now++;spi_irq(&s,0);int received=irq[49];
 if(received){
  /* Real clear-register path releases the event; draining bytes uses the
   * same production model function, not a direct pending-flag assignment. */
  uint64_t v=1;assert(spi_access(&s,0xb0b38028,&v,4,1));assert(!s.spi[0].rxnew&&!irq[49]);
  for(int i=0;i<4;i++)assert(spi_access(&s,0xb0b38090,&v,4,0));
  assert(s.spi[0].nrx==0);
  input("",16);link_poll(&s);now+=1000000;spi_irq(&s,0);assert(s.link.wait&&!s.spi[0].rxnew&&!irq[49]);
  input("11 x d0 00 00 00\n",1);stl_le_p(s.reg+0xb3804c,0);link_poll(&s);
  assert(s.spi[0].nrx==1&&s.spi[0].rx[0]==0xd0&&!irq[49]);
  now+=20000;spi_irq(&s,0);assert(irq[49]);
  stl_le_p(s.reg+0xb38024,0);spi_irq(&s,0);assert(!irq[49]);
  stl_le_p(s.reg+0xb38024,1);spi_irq(&s,0);assert(irq[49]);
 }
 printf("{\"bytes_received\":true,\"event_at_deadline\":%s,\"deadline_preserved\":true,\"no_early_irq\":true}\n",received?"true":"false");
 fclose(s.link.in);fclose(s.link.out);return 0;
}
'''

def function(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]

results = {}
for label, text in [('control', original), ('candidate', transform(original))]:
    body = function(text, 'static void spi_irq(', 'static uint32_t kss_get(')
    body += function(text, 'static void spi_finish(', '/* MINIKSS_LINKSUB=')
    body += function(text, 'static void link_poll(void *o)\n{', '/* ---- CAN controller:')
    source = a.output / (label + '.c')
    source.write_text(prefix + body + suffix)
    binary = a.output / label
    command = ['clang', '-O2', '-std=c11', '-Wall', str(source), '-o', str(binary)]
    r = subprocess.run(command, capture_output=True, text=True)
    (a.output / (label + '-build.stderr')).write_text(r.stderr)
    (a.output / (label + '-command.json')).write_text(json.dumps(command) + '\n')
    r.check_returncode()
    r = subprocess.run([str(binary.resolve())], capture_output=True, text=True)
    (a.output / (label + '.stdout')).write_text(r.stdout)
    (a.output / (label + '.stderr')).write_text(r.stderr)
    r.check_returncode()
    results[label] = json.loads(r.stdout)
assert not results['control']['event_at_deadline']
assert results['candidate']['event_at_deadline']
results.update(passed=True, scope=__doc__, source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest())
(a.output / 'result.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps(results))
