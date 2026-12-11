// Host-only feed simulator for the unchanged drawing/cleanup integration.
#include "factory_rpm.hpp"
#include <time.h>
#include <cstdlib>
#include <cstring>
#include <cstdio>
namespace supra {
static uint64_t initial=0;
static uint64_t ms(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
FactoryRpmStatus factoryRpmStatus(){return FactoryRpmStatus();}
bool startFactoryRpm(){initial=ms();return !getenv("SUPRA_TEST_FEED_UNAVAILABLE");}
bool startFactorySport(bool){return startFactoryRpm();}
void setFactorySportDemand(bool){}
unsigned factorySportStalled(unsigned){return 0;}
FactorySportReadings latestFactorySport(){
 static FactorySportReadout feed;const uint64_t t=ms();
 nbt::most::View m;std::memset(&m,0,sizeof(m));m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.op=12;
 unsigned char units[12]={0},scale[8]={4,5,0,0,0,0,0,0},values[2]={80,84};units[9]=units[10]=2;
 if(!(getenv("SUPRA_TEST_SPORT_STALE")&&t-initial>400)){
  m.fkt=0xc1f;m.data=units;m.len=12;feed.consume(m,0x205e,t);
  m.fkt=0xc7a;m.data=scale;m.len=8;feed.consume(m,0x205e,t);
  m.fkt=0xc7b;m.data=values;m.len=2;feed.consume(m,0x205e,t);
 }
 return feed.readings(t);
}
Sample latestFactoryGear(){Sample raw;nbt::most::View m;std::memset(&m,0,sizeof(m));unsigned char payload=7;m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.fkt=0x228;m.op=12;m.data=&payload;m.len=1;decodeFactoryGear(m,0x205e,ms()/100*100,raw);if(getenv("SUPRA_TEST_GEAR_STALE")&&ms()-initial>400)raw.at=initial;return raw;}
Sample latestFactoryRpm(){
 const char* path=getenv("SUPRA_TEST_RPM_FILE");if(path){Sample r;FILE* f=fopen(path,"r");unsigned long long at=0;double value=0;if(f&&fscanf(f,"%lf %llu",&value,&at)==2){r.valid=true;r.value=value;r.at=at;}if(f)fclose(f);return r;}
 Sample s;s.valid=true;s.value=getenv("SUPRA_TEST_RPM_RAMP")?2000+100*((ms()-initial)/100):6500;s.at=ms()/100*100;if(getenv("SUPRA_TEST_FEED_STALE")&&ms()-initial>400)s.at=initial;return s;}
// Compatibility for current workers; this remains the disclosed100ms host
// source stub and is not a fixture for measuring production RPM latency.
bool waitFactoryRpm(uint64_t previous,unsigned timeoutMs){
 const uint64_t end=ms()+timeoutMs;
 while(ms()<end){if(latestFactoryRpm().at!=previous)return true;timespec delay={0,1000000};nanosleep(&delay,0);}
 return latestFactoryRpm().at!=previous;
}
}
