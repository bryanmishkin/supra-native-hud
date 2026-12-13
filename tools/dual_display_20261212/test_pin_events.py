#!/usr/bin/env python3
"""Execute actual generated link_pin code; compare complete wire-level events.

OS timer boundaries are inert. This proves event preservation and reduced host
IPC, not real receiver timing or restart reliability.
"""
import argparse, hashlib, json, subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for n in ('control','candidate','output'):p.add_argument('--'+n,type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False)
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#define QEMU_CLOCK_VIRTUAL 0
typedef struct {FILE *link_out;void *link;} MiniDig;
static int64_t clock_ns,link_x_ns,link_rdy_ns,link_gap;
static int link_waitrdy,link_rdypin=0x103,link_rdylevel=-1,wakes;
static int64_t qemu_clock_get_ns(int x){(void)x;return clock_ns;}
static int64_t qemu_clock_get_ms(int x){(void)x;return clock_ns/1000000;}
static void timer_mod_ns(void *x,int64_t n){(void)x;(void)n;}
static void link_wake(void){wakes++;}
'''
suffix=r'''
int main(void){
 MiniDig s={stdout,0};
 for(int i=0;i<300;i++){
  clock_ns=(int64_t)i*1000000;
  link_pin(&s,0x103,(i/10)&1);
  link_pin(&s,0x106,0);
  link_pin(&s,0x108,1);
  link_pin(&s,0x111,(i/17)&1);
 }
 fprintf(stderr,"%d\n",wakes);
 return 0;
}
'''
results={};sequences={}
for label,source in [('control',a.control),('candidate',a.candidate)]:
 text=source.read_text();start=text.index('static void link_pin(void *o, int n, int level)');end=text.index('static void link_step(void *o)',start)
 unit=a.output/(label+'.c');unit.write_text(prefix+text[start:end]+suffix);exe=a.output/label
 build=subprocess.run(['clang','-std=c11','-Wall','-Wextra',str(unit),'-o',str(exe)],capture_output=True,text=True)
 (a.output/(label+'-build.stderr')).write_text(build.stderr);build.check_returncode()
 run=subprocess.run([str(exe.resolve())],capture_output=True,text=True);run.check_returncode()
 (a.output/(label+'.stdout')).write_text(run.stdout);(a.output/(label+'.stderr')).write_text(run.stderr)
 rows=[x.split() for x in run.stdout.splitlines()];levels={};events=[]
 for ms,kind,pin,level in rows:
  assert kind=='p'
  if pin not in levels or levels[pin]!=level:events.append((ms,pin,level))
  levels[pin]=level
 sequences[label]=events
 results[label]=dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),published_records=len(rows),wake_calls=int(run.stderr),level_events=len(events))
assert sequences['control']==sequences['candidate']
assert results['control']['published_records']==1200
assert results['candidate']['published_records']==results['candidate']['level_events']==50
assert results['candidate']['wake_calls']==50
assert sequences['candidate'][:4]==[('0','1.3','0'),('0','1.6','0'),('0','1.8','1'),('0','1.17','0')]
results.update(passed=True,all_transitions_and_initial_levels_preserved=True,scope=__doc__)
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results))
