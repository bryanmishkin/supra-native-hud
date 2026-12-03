#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include "standalone_wire.hpp"
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <time.h>
static double micros(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e6+t.tv_nsec/1000.;}
static double percentile(std::vector<double> a,double q){std::sort(a.begin(),a.end());return a[unsigned((a.size()-1)*q)];}
int main(int argc,char** argv){
 if(argc!=2)return 2;
 std::vector<double> rendering,encoding;unsigned bytes=0,maxBytes=0;
 for(unsigned i=0;i<4000;++i){
  supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;
  supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;in.rpm.valid=true;in.rpm.at=1000+i*100;in.rpm.value=700+(i%61)*100;
  supra::HudCore core(c);supra::Frame f=core.update(in,in.rpm.at).frame;f.boostVisible=true;f.boostPsi=(i%200)*.1;
  supra::V2WideOptions o;o.nowMs=in.rpm.at;o.simulated=true;o.shiftMode=supra::V2WideOptions::Flash;o.performanceValidated=o.gearValidated=true;
  o.horsepower.valid=o.torqueLbFt.valid=o.gear.valid=true;o.horsepower.at=o.torqueLbFt.at=o.gear.at=in.rpm.at;o.horsepower.value=i%500;o.torqueLbFt.value=i%400;o.gear.value=1+i%6;
  double begin=micros();supra::Bytes raw=supra::tachBitmapV2Wide(f,o);double middle=micros();supra::Bytes encoded=supra::encodeRle(raw,true);double end=micros();
  if(i>=100){rendering.push_back(middle-begin);encoding.push_back(end-middle);bytes+=encoded.size();if(encoded.size()>maxBytes)maxBytes=encoded.size();}
  if(i==58){std::ofstream out(argv[1],std::ios::binary);out.write((const char*)&raw[0],raw.size());if(!out)return 3;}
 }
 printf("{\"scope\":\"host renderer and encoder only, not vehicle latency\",\"measured_frames\":%u,\"render_us_p50\":%.3f,\"render_us_p95\":%.3f,\"render_us_p99\":%.3f,\"encode_us_p50\":%.3f,\"encode_us_p99\":%.3f,\"mean_encoded_bytes\":%u,\"max_encoded_bytes\":%u}\n",unsigned(rendering.size()),percentile(rendering,.5),percentile(rendering,.95),percentile(rendering,.99),percentile(encoding,.5),percentile(encoding,.99),bytes/unsigned(rendering.size()),maxBytes);
}
