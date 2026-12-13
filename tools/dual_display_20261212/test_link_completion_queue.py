#!/usr/bin/env python3
"""Execute generated native peripheral link_poll, with inert IRQ/SPI boundaries.

This reproduces host-model head-of-line blocking. It does not execute firmware
or establish that this fault caused every retained receiver failure.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for name in ('control','candidate','output'):p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False)
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <time.h>
#define QEMU_CLOCK_VIRTUAL 0
struct Spi {unsigned rx[64];int nrx,rxnew;};
typedef struct {struct {FILE *in,*out;char *fin;long pos;void*t;int wait,n,nk,k[16],req,reqport,reqbit,rdy,rdylv;long long wait0;}link;struct Spi spi[1];int log;unsigned char reg[0x620010];} MiniKss;
static unsigned pending;static int irq_count,finished,kss_linku;
static uint32_t reg32(MiniKss*s,uint32_t a){(void)s;(void)a;return pending;}
static uint32_t ldl_le_p(void*p){uint32_t x;memcpy(&x,p,4);return x;}
static void stl_le_p(void*p,uint32_t x){memcpy(p,&x,4);pending=x;}
static int64_t qemu_clock_get_ns(int x){(void)x;return 10000000000LL;}
static int64_t qemu_clock_get_ms(int x){return qemu_clock_get_ns(x)/1000000;}
#define qemu_log(...) ((void)0)
static void irc_set(MiniKss*s,int n,int v){(void)s;(void)n;(void)v;irq_count++;}
static uint8_t bitrev(uint8_t b){uint8_t x=0;for(int i=0;i<8;i++){x=x*2+(b&1);b>>=1;}return x;}
static void spi_finish(MiniKss*s,struct Spi*p,int n){(void)s;(void)p;assert(n==16);finished++;}
static void spi_run(MiniKss*s,struct Spi*p){(void)s;(void)p;}
static void link_wake(void){}
static void timer_mod(void*t,int64_t n){(void)t;(void)n;}
'''
suffix=r'''
static MiniKss s;
static void init(const char*text){
 setenv("MINIKSS_LINKEDGE","1",1);setenv("MINIKSS_LINKHOLD","1",1);
 setenv("MINIKSS_RDYBIT","28",1);setenv("MINIKSS_LINKFAST","1",1);
 s.link.in=tmpfile();assert(s.link.in);fputs(text,s.link.in);fflush(s.link.in);rewind(s.link.in);
 s.link.reqbit=-1;s.link.rdy=0x103;s.link.wait=1;s.link.n=16;s.link.nk=4;
 for(int i=0;i<4;i++)s.link.k[i]=4;pending=1u<<28;
}
int main(int argc,char**argv){
 if(argc>1&&!strcmp(argv[1],"overflow")){
  char lines[10000]="";for(int i=0;i<257;i++)strcat(lines,i%2?"10 p 1.3 0\n":"10 p 1.3 1\n");
  init(lines);link_poll(&s);return 7;
 }
 init("10 p 1.3 1\n11 x 01 23 45 67 89 ab cd ef 10 32 54 76 98 ba dc fe\n12 p 1.3 0\n13 p 1.3 1\n");
 link_poll(&s);
 printf("{\"waiting_after_first\":%d,\"finished\":%d,\"irq_before_clear\":%d,\"level_before_clear\":%d,\"rx_words\":[%u,%u,%u,%u]",s.link.wait,finished,irq_count,s.link.rdylv,s.spi[0].rx[0],s.spi[0].rx[1],s.spi[0].rx[2],s.spi[0].rx[3]);
 if(!s.link.wait){
  assert(finished==1&&irq_count==0&&s.link.rdylv==0&&s.spi[0].nrx==4&&s.spi[0].rxnew==1);
  const int want[]={1,0,1};
  for(int i=0;i<3;i++){pending=0;link_poll(&s);assert(s.link.rdylv==want[i]);assert(irq_count==i+1);}
  pending=0;link_poll(&s);assert(irq_count==3&&finished==1);
  printf(",\"ordered_edges\":[1,0,1]");
 }
 puts("}");fclose(s.link.in);return 0;
}
'''
results={}
for label,path in (('control',a.control),('candidate',a.candidate)):
 text=path.read_text();start=text.index('static void link_poll(void *o)\n{');end=text.index('static int spi_access(',start)
 helper=text[text.index('/* A deferred ready interrupt'):text.index('static void link_poll(void *o);')] if label=='candidate' else ''
 source=a.output/(label+'.c');source.write_text(prefix+helper+text[start:end]+suffix);exe=a.output/label
 build=subprocess.run(['clang','-std=c11','-O2','-Wall',str(source),'-o',str(exe)],capture_output=True,text=True)
 (a.output/(label+'-build.stderr')).write_text(build.stderr);build.check_returncode()
 run=subprocess.run([str(exe.resolve())],capture_output=True,text=True);run.check_returncode()
 (a.output/(label+'.stdout')).write_text(run.stdout);results[label]=json.loads(run.stdout)
 results[label]['source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
assert results['control']['waiting_after_first']==1 and results['control']['finished']==0
assert results['candidate']['waiting_after_first']==0 and results['candidate']['finished']==1
assert results['candidate']['ordered_edges']==[1,0,1]
# Original FP SPI packs bit-reversed wire bytes into little-endian words.
assert results['candidate']['rx_words']==[0xe6a2c480,0xf7b3d591,0x6e2a4c08,0x7f3b5d19]
run=subprocess.run([str((a.output/'candidate').resolve()),'overflow'],capture_output=True,text=True)
(a.output/'overflow.stderr').write_text(run.stderr)
assert run.returncode<0 and 'overflow; run invalid' in run.stderr
results.update(passed=True,bounded_overflow_refuses=True,scope=__doc__)
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
