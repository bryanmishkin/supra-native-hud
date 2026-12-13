#!/usr/bin/env python3
"""Execute generated exchange code for the observed disabled startup transfer."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from spi_reset_contract import gate_disabled_exchange
p=argparse.ArgumentParser(description=__doc__)
for n in ('source','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False);original=a.source.read_text()
prefix=r'''
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
struct Spi {uint32_t r[16],tx[64],rx[64];int ntx,nrx;};
static int irqs;
static void spi_irq(struct Spi*p){(void)p;irqs++;}
'''
suffix=r'''
int main(void){
 struct Spi p={0};uint8_t in[16]={0},out[16];memset(out,0xa5,sizeof out);
 spi_exchange(&p,in,out,1);
 int untouched=!p.nrx&&!p.ntx&&!p.r[6]&&!irqs;
 assert(!out[0]&&!out[1]&&!out[2]&&!out[3]);
 if(untouched){
  p.r[2]=1;p.tx[0]=0xd0;p.ntx=1;in[0]=0xe1;
  spi_exchange(&p,in,out,1);assert(out[0]==0xd0&&p.rx[0]==0xe1&&p.nrx==1&&p.ntx==0&&irqs==1&&(p.r[6]&0x80));
  memset(&p,0,sizeof p);p.r[2]=1|(127u<<20);p.ntx=4;irqs=0;
  setenv("MINIDIG_LINKLE","1",1);
  for(int i=0;i<4;i++)p.tx[i]=0x04030201u+0x04040404u*i;
  for(int i=0;i<16;i++)in[i]=16-i;
  spi_exchange(&p,in,out,16);
  for(int i=0;i<16;i++)assert(out[i]==i+1);
  assert(p.nrx==4&&p.ntx==0&&p.rx[0]==0x0d0e0f10&&irqs==1);
  p.r[2]=0;int rx=p.nrx;uint32_t stat=p.r[6];irqs=0;
  spi_exchange(&p,in,out,16);assert(p.nrx==rx&&p.r[6]==stat&&!irqs);
 }
 printf("{\"disabled_state_unchanged\":%s,\"idle_bytes_preserved\":true}\n",untouched?"true":"false");return 0;
}
'''
results={}
for label,source in [('control',original),('candidate',gate_disabled_exchange(original))]:
 start=source.index('static void spi_exchange(');end=source.index('/* ---- the link',start)
 f=a.output/(label+'.c');f.write_text(prefix+source[start:end]+suffix);exe=a.output/label
 r=subprocess.run(['clang','-O2','-std=c11',str(f),'-o',str(exe)],capture_output=True,text=True);(a.output/(label+'-build.stderr')).write_text(r.stderr);r.check_returncode()
 r=subprocess.run([str(exe.resolve())],capture_output=True,text=True);(a.output/(label+'.stdout')).write_text(r.stdout);(a.output/(label+'.stderr')).write_text(r.stderr);r.check_returncode();results[label]=json.loads(r.stdout)
assert not results['control']['disabled_state_unchanged'] and results['candidate']['disabled_state_unchanged']
results.update(passed=True,scope=__doc__,source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),physical_MISO_level_verified=False)
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
