#!/usr/bin/env python3
"""Run the generated reset helper with explicit clock/GPIO/SPI boundaries."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('source','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False);s=a.source.read_text();start=s.index('static void link_power_snapshot(');end=s.index('static void link_step(void *o)\n{',start)
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <inttypes.h>
#include <assert.h>
#define QEMU_CLOCK_VIRTUAL 0
struct Spi {uint32_t r[16];};
typedef struct {FILE*link_in,*link_out;long link_pos;void*req;struct Spi spi[5];} MiniDig;
static int levels[8],nlevels,exchanges;
static int64_t qemu_clock_get_ms(int x){return 0;}
static void qemu_set_irq(void*p,int v){assert(nlevels<8);levels[nlevels++]=v;}
static void spi_exchange(struct Spi*p,const uint8_t*in,uint8_t*out,int n){assert(!(p->r[2]&1));assert(n>0);exchanges++;memset(out,0,(n+3)&~3);}
'''
suffix=r'''
int main(int argc,char**argv){
 assert(argc==2);MiniDig s={0};s.link_in=tmpfile();s.link_out=tmpfile();assert(s.link_in&&s.link_out);
 if(!strcmp(argv[1],"malformed"))fputs("g 2\n",s.link_in);
 else if(!strcmp(argv[1],"enabled")){fputs("x 00\n",s.link_in);s.spi[1].r[2]=1;}
 else if(!strcmp(argv[1],"empty")){}
 else if(!strcmp(argv[1],"partial"))fputs("g 1\ng 0",s.link_in);
 else fputs("x 00\ng 1\ng 0\ng 1\n",s.link_in);
 fflush(s.link_in);link_power_snapshot(&s);
 if(!strcmp(argv[1],"malformed")||!strcmp(argv[1],"enabled"))return 9;
 if(!strcmp(argv[1],"empty")){assert(!nlevels&&!exchanges&&!s.link_pos);}
 else if(!strcmp(argv[1],"partial")){assert(nlevels==1&&levels[0]==1&&s.link_pos==4&&!exchanges);fseek(s.link_in,s.link_pos,SEEK_SET);char b[4]={0};assert(fread(b,1,3,s.link_in)==3&&!memcmp(b,"g 0",3));}
 else {assert(nlevels==1&&levels[0]==1&&exchanges==1&&s.link_pos==17);rewind(s.link_out);char b[80];assert(fgets(b,sizeof b,s.link_out));assert(!strcmp(b,"0 x 00 00 00 00\n"));assert(!fgets(b,sizeof b,s.link_out));}
 fclose(s.link_in);fclose(s.link_out);puts("PASS");return 0;
}
'''
src=a.output/'test.c';src.write_text(prefix+s[start:end]+suffix);exe=a.output/'test';cmd=['clang','-O2','-std=c11','-Wall',str(src),'-o',str(exe)];r=subprocess.run(cmd,capture_output=True,text=True);(a.output/'build.json').write_text(json.dumps(dict(argv=cmd,returncode=r.returncode,stderr=r.stderr)));r.check_returncode();results={}
for name in ('normal','empty','partial','malformed','enabled'):
 r=subprocess.run([str(exe.resolve()),name],capture_output=True,text=True);(a.output/(name+'.stdout')).write_text(r.stdout);(a.output/(name+'.stderr')).write_text(r.stderr);expected=0 if name in ('normal','empty','partial') else -6;assert r.returncode==expected,(name,r.returncode,r.stderr);results[name]=dict(returncode=r.returncode,passed=True)
results.update(passed=True,source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),scope=__doc__,native_execution=False,protocol_ack_generated=False);(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
