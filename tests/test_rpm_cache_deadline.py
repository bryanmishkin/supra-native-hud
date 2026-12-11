"""Literal production function, modeled clock/cache; no transport or car."""
import argparse,hashlib,json,subprocess
from pathlib import Path
PREFIX=r'''
#define SUPRA_FACTORY_RPM
#define SUPRA_V22
#include <stdint.h>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cerrno>
#include <stdexcept>
#include <string>
struct Sample {bool valid;uint64_t at;double value;};
static uint64_t tick=1000;static Sample cached={true,1000,3000};static unsigned cacheReads=0;static bool stopped=false;
static uint64_t now(){return tick;}
static void fail(const char* why){throw std::runtime_error(why);}
static void fake_sleep(unsigned us){tick+=us/1000;}
#define usleep fake_sleep
struct Monitor {bool yield;Monitor():yield(false){}void guard(){}};
static bool startFactoryRpm(){return true;}
static Sample latestFactoryRpm(){++cacheReads;return cached;}
'''
MAIN=r'''
int main(int argc,char** argv){
 if(argc!=5)return 64;Monitor m;uint64_t stamp=0;rpmSample(0,0,stamp,m);
 tick=1000+strtoul(argv[1],0,10);cached.at=strtoul(argv[2],0,10);cached.valid=atoi(argv[3]);
 if(atoi(argv[4])==1)m.yield=true;if(atoi(argv[4])==2)stopped=true;
 unsigned before=cacheReads;uint64_t start=tick;bool accepted=false;std::string why;
 try{rpmSample(0,0,stamp,m);accepted=true;}catch(const std::exception& e){why=e.what();}
 printf("{\"accepted\":%s,\"stamp\":%llu,\"reads\":%u,\"wait_ms\":%llu,\"reason\":\"%s\"}\n",accepted?"true":"false",(unsigned long long)stamp,cacheReads-before,(unsigned long long)(tick-start),why.c_str());
}
'''
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 source=Path(__file__).resolve().parents[1]/'tools/supra_standalone.cpp';text=source.read_text();body=text[text.index('static double rpmSample('):text.index('#include "pressure_reader.inc"')]
 f=a.out/'literal-rpm.cpp';f.write_text(PREFIX+body+MAIN);exe=a.out/'literal-rpm'
 c=subprocess.run(['c++','-std=c++98','-Wall','-Wextra','-Werror',str(f),'-o',str(exe)],capture_output=True,text=True);(a.out/'compile.stdout').write_text(c.stdout);(a.out/'compile.stderr').write_text(c.stderr);c.check_returncode()
 cases=[(299,1298,1,0,True),(300,1299,1,0,True),(357,1356,1,0,True),(5000,5999,1,0,True),(200,1000,1,0,True),(357,1000,1,0,False),(357,1356,0,0,False),(357,1400,1,0,False),(357,999,1,0,False),(357,1356,1,1,False),(357,1356,1,2,False)]
 results=[]
 for gap,stamp,valid,control,accepted in cases:
  r=json.loads(subprocess.check_output([str(exe),str(gap),str(stamp),str(valid),str(control)]));assert r['accepted']==accepted,(gap,r)
  if accepted:assert r['stamp']==stamp and r['reads']==1 and r['wait_ms']==0,r
  if gap>=300:assert r['wait_ms']==0,r
  if control:assert r['reads']==0,r
  results.append(dict(gap_ms=gap,cached_stamp=stamp,valid=bool(valid),control=control,**r))
 result=dict(function_sha256=hashlib.sha256(body.encode()).hexdigest(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scope=__doc__,cases=results,passed=True)
 (a.out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
