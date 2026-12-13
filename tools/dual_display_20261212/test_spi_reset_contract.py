#!/usr/bin/env python3
"""Execute actual generated SPI register code at inert IRQ/master boundaries."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from spi_reset_contract import transform

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--source', type=Path, required=True)
p.add_argument('--reference', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args(); a.output.mkdir(exist_ok=False)
original = a.source.read_text()
reference = a.reference.read_text()
assert 'imx_spi_soft_reset(s);' in reference
assert 'CONREG is not updated on soft reset' in reference
prefix = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef uint64_t hwaddr;
typedef struct {int unused;} MiniDig;
struct Spi {MiniDig*s;uint32_t r[16],tx[64],rx[64];int ntx,nrx,n,irq;};
struct CpuClass {unsigned (*get_pc)(void*);};
struct Cpu {struct CpuClass*cc;};
static struct Cpu *current_cpu;
static int irq_level, master_calls;
#define LOG(...) ((void)0)
static void qemu_set_irq(int irq,int level){(void)irq;irq_level=level;}
static void spi_master(struct Spi*p,int ch){(void)p;(void)ch;master_calls++;}
'''
suffix = r'''
int main(void){
 MiniDig model={0};struct Spi p={.s=&model};
 p.r[2]=0x07f00001;p.r[4]=0xc0;p.r[5]=0x120001;p.r[6]=0xc0;
 p.ntx=3;p.nrx=4;spi_irq(&p);assert(irq_level);
 spi_write(&p,8,0x07f00000,4);
 int reset_ok=p.r[2]==0x07f00000&&p.r[4]==0&&p.r[5]==0&&p.r[6]==0&&p.ntx==0&&p.nrx==0&&!irq_level;
 spi_write(&p,0x10,0xff,4);spi_write(&p,4,0xabcdef01,4);
 int disabled_ignored=p.r[4]==0&&p.ntx==0;
 if(reset_ok&&disabled_ignored){
  assert(spi_read(&p,0x18,4)==3);
  spi_write(&p,8,1,4);spi_write(&p,4,0x12345678,4);
  assert(p.ntx==1&&p.tx[0]==0x12345678&&!master_calls);
  p.rx[0]=0x89abcdef;p.nrx=1;assert(spi_read(&p,0,4)==0x89abcdef&&p.nrx==0);
  p.r[6]=0xc0;spi_write(&p,0x18,0x80,4);assert(p.r[6]==0x40&&p.ntx==1);
  spi_write(&p,8,0,4);assert(spi_read(&p,0x18,4)==3&&p.ntx==0);
  spi_write(&p,8,1,4);assert(!irq_level&&p.r[4]==0&&p.r[6]==0);
 }
 printf("{\"soft_reset_complete\":%s,\"disabled_writes_ignored\":%s,\"irq_level\":%d}\n",reset_ok?"true":"false",disabled_ignored?"true":"false",irq_level);
 return 0;
}
'''
results = {}
for label, source in [('control', original), ('candidate', transform(original))]:
    start = source.index('static uint32_t spi_stat(struct Spi *p)')
    end = source.index('static void spi_master(struct Spi *p, int ch)\n{', start)
    f = a.output/(label+'.c'); f.write_text(prefix+source[start:end]+suffix)
    exe = a.output/label
    r = subprocess.run(['clang','-std=c11','-O2','-Wall',str(f),'-o',str(exe)],capture_output=True,text=True)
    (a.output/(label+'-build.stderr')).write_text(r.stderr); r.check_returncode()
    r = subprocess.run([str(exe.resolve())],capture_output=True,text=True)
    (a.output/(label+'.stdout')).write_text(r.stdout)
    (a.output/(label+'.stderr')).write_text(r.stderr); r.check_returncode()
    results[label] = json.loads(r.stdout)
assert not results['control']['soft_reset_complete']
assert not results['control']['disabled_writes_ignored']
assert results['candidate']['soft_reset_complete'] and results['candidate']['disabled_writes_ignored']
results.update(passed=True, scope=__doc__, receiver_execution=False,
               inputs={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [a.source,a.reference,Path(__file__),Path(__file__).with_name('spi_reset_contract.py')]})
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))
