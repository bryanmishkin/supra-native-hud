#!/usr/bin/env python3
"""Execute generated IPU frame/register functions at inert memory/timer boundaries.

Hardware contracts: i.MX6DQRM rev2 sections37.4.12.2,37.5.46,37.5.76-83.
This is not receiver execution or proof of physical capture behavior.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('control','candidate','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False)
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t hwaddr;
#define QEMU_CLOCK_VIRTUAL 0
#define LOG(...) ((void)0)
struct Ipu {void *s;const char *name;uint32_t *r;void *timer;uint64_t frames;void *cap;int caplive;};
static int copies,selected[8],source=1;
static int64_t qemu_clock_get_ns(int x){return 1000000000;}
static void timer_mod(void *t,int64_t n){}
static unsigned cur_pc(void){return 0;}
static int capture_source_on(void){return source;}
static void capture_observe(struct Ipu *u,const char *k,unsigned a,unsigned v){}
static void ipu_irq(struct Ipu *u){}
static void ipu_capture(struct Ipu *u){selected[copies++]=u->r[0x150/4]&u->r[0x23c/4]&1;}
static uint32_t regs[0x10000/4];
static struct Ipu u={0,"ipu1",regs,0,0,0,1};
static void reset(void){memset(regs,0,sizeof(regs));copies=0;source=1;regs[0]=1;regs[0x8004/4]=1;}
'''
suffix=r'''
static void result(const char *name,int pass,int last){printf("\"%s\":%s%s",name,pass?"true":"false",last?"}":",");}
int main(void){setenv("SUPRA_MIPI_LINK","test",1);printf("{");
 reset();regs[0x150/4]=1;ipu_frame(&u);result("no_ready_no_capture_or_eof",copies==0&&!(regs[0x200/4]&1),0);
 reset();ipu_frame(&u);ipu_frame(&u);result("single_buffer_source_triggered",copies==2&&(regs[0x200/4]&1),0);
 reset();regs[0x150/4]=regs[0x268/4]=regs[0x270/4]=1;ipu_frame(&u);ipu_frame(&u);ipu_frame(&u);result("double_buffer_write_then_toggle",copies==2&&selected[0]==0&&selected[1]==1&&!(regs[0x23c/4]&1),0);
 reset();regs[0x268/4]=1;source=0;ipu_frame(&u);result("source_off_preserves_ready",copies==0&&regs[0x268/4]==1&&!(regs[0x200/4]&1),0);
 reset();regs[0]=0;regs[0x268/4]=1;ipu_frame(&u);result("csi_disabled_no_capture",copies==0&&!(regs[0x200/4]&1),0);
 reset();regs[0x8004/4]=0;regs[0x268/4]=1;ipu_frame(&u);result("dma_disabled_no_capture",copies==0&&!(regs[0x200/4]&1),0);
 reset();regs[0x8004/4]=1u<<23;ipu_frame(&u);result("display_channel_unchanged",(regs[0x200/4]&(1u<<23))!=0,0);
 reset();regs[0x200/4]=1;source=0;ipu_frame(&u);result("pending_irq_not_erased",regs[0x200/4]==1,0);
 reset();int clear=1,set=1;for(int i=0;i<8;i++){unsigned a=0x268+4*i,b=i<4?28+i:24+i-4;regs[a/4]=5;regs[0xe4/4]=1u<<b;ipu_write(&u,a,1,4);clear&=regs[a/4]==4;regs[0xe4/4]=0;ipu_write(&u,a,2,4);set&=regs[a/4]==6;}
 result("gpr_write_one_clear_all_eight",clear,0);result("gpr_write_one_set_all_eight",set,1);puts("");return 0;}
'''
results={}
for label,path in [('control',a.control),('candidate',a.candidate)]:
 s=path.read_text();frame=s[s.index('static void ipu_frame(void *o)'):s.index('static uint64_t ipu_read(')];write=s[s.index('static void ipu_write('):s.index('static const MemoryRegionOps ipu_ops')]
 unit=a.output/(label+'.c');unit.write_text(prefix+frame+write+suffix);exe=a.output/label
 r=subprocess.run(['clang','-std=c11','-Wall','-Wno-unused-function','-Wno-unused-parameter',str(unit),'-o',str(exe)],capture_output=True,text=True)
 (a.output/(label+'-build.stdout')).write_text(r.stdout);(a.output/(label+'-build.stderr')).write_text(r.stderr);r.check_returncode()
 r=subprocess.run([str(exe.resolve())],capture_output=True,text=True);(a.output/(label+'.stdout')).write_text(r.stdout);(a.output/(label+'.stderr')).write_text(r.stderr);r.check_returncode()
 results[label]=dict(source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),cases=json.loads(r.stdout))
assert not results['control']['cases']['no_ready_no_capture_or_eof']
assert not results['control']['cases']['gpr_write_one_clear_all_eight']
assert all(results['candidate']['cases'].values())
results.update(passed=True,scope=__doc__)
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
