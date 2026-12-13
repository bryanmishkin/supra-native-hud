#!/usr/bin/env python3
"""Execute generated emulator link_pin code with inert GPIO/timer boundaries.

This checks the peripheral edge contract, not receiver firmware or car timing.
The unchanged-level case must fail on the old source and pass on the candidate.
"""
import argparse, hashlib, json, subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--control',type=Path,required=True)
p.add_argument('--candidate',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();a.output.mkdir(exist_ok=False)
prefix=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <assert.h>
#define QEMU_CLOCK_VIRTUAL 0
typedef struct {FILE *link_out;void *link;} MiniDig;
static int64_t clock_ns,link_x_ns,link_rdy_ns,link_gap;
static int link_waitrdy,link_rdypin=0x103,link_rdylevel=-1,timers;
static int64_t qemu_clock_get_ns(int x){(void)x;return clock_ns;}
static int64_t qemu_clock_get_ms(int x){(void)x;return clock_ns/1000000;}
static void timer_mod_ns(void *x,int64_t n){(void)x;(void)n;timers++;}
static void link_wake(void){}
'''
suffix=r'''
int main(void){
 MiniDig s={0};int same,edge,other,initial;
 link_rdylevel=1;link_waitrdy=1;link_rdy_ns=7;clock_ns=20;
 link_pin(&s,0x103,1);
 same=link_waitrdy==1&&link_rdy_ns==7&&timers==0;
 link_waitrdy=1;clock_ns=21;timers=0;
 link_pin(&s,0x103,0);
 edge=link_waitrdy==0&&link_rdy_ns==21&&timers==1;
 link_waitrdy=1;clock_ns=22;timers=0;
 link_pin(&s,0x504,1);
 other=link_waitrdy==1&&link_rdy_ns==21&&timers==0;
 link_rdylevel=-1;link_waitrdy=1;clock_ns=23;timers=0;
 link_pin(&s,0x103,1);
 initial=link_waitrdy==0&&link_rdy_ns==23&&timers==1;
 printf("{\"same_level_preserves_pending\":%s,\"real_edge_releases\":%s,\"other_pin_preserves_pending\":%s,\"initial_level_delivered\":%s}\n",same?"true":"false",edge?"true":"false",other?"true":"false",initial?"true":"false");
 return edge&&other&&initial?0:2;
}
'''
results={}
for label,source in [('control',a.control),('candidate',a.candidate)]:
 text=source.read_text();start=text.index('static void link_pin(void *o, int n, int level)');end=text.index('static void link_step(void *o)',start)
 unit=a.output/(label+'.c');unit.write_text(prefix+text[start:end]+suffix)
 exe=a.output/label
 build=subprocess.run(['clang','-std=c11','-Wall','-Wextra',str(unit),'-o',str(exe)],capture_output=True,text=True)
 (a.output/(label+'-build.stdout')).write_text(build.stdout);(a.output/(label+'-build.stderr')).write_text(build.stderr);build.check_returncode()
 run=subprocess.run([str(exe.resolve())],capture_output=True,text=True);run.check_returncode()
 (a.output/(label+'.stdout')).write_text(run.stdout);(a.output/(label+'.stderr')).write_text(run.stderr)
 results[label]={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'cases':json.loads(run.stdout)}
assert results['control']['cases']['same_level_preserves_pending'] is False
assert all(results['candidate']['cases'].values())
results.update(passed=True,scope=__doc__)
(a.output/'result.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results))
