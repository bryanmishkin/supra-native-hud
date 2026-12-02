// Offline factory-format fixtures -> decoder -> readout -> production bitmap.
// These are synthetic messages, not captured or live vehicle telemetry.
#include "factory_sport_readings.hpp"
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include "v2_controller_menu.hpp"
#include <fstream>
#include <cstdio>
#include <cstring>
#include <cassert>
int main(int argc,char** argv){
 if(argc!=2)return 2;
 supra::FactorySportReadout readout;supra::V2ControllerMenu menu;unsigned char rotary[8]={0,0,0,0,0,0,0,255},keys[7]={0};
 nbt::most::View ctl;std::memset(&ctl,0,sizeof(ctl));ctl.varTag=2;ctl.src=0x1234;ctl.dst=0x205e;ctl.fblock=0xe5;ctl.inst=3;ctl.op=12;
 nbt::most::View m;std::memset(&m,0,sizeof(m));
 m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.op=12;
 unsigned char units[12]={0},scale[8]={4,5,0,0,0,0,0,0},values[2]={80,84};
 units[9]=units[10]=2;
 char path[4096];::snprintf(path,sizeof(path),"%s/factory-readings.csv",argv[1]);
 std::ofstream log(path);log<<"frame,time,rpm,power,torque,power_valid,torque_valid,power_unit,torque_unit\n";
 for(unsigned i=0;i<85;++i){
  const uint64_t now=1000+i*100;
  // Refresh fixture configuration; the last frame explicitly ages readings out.
  if(i<84){
   m.fkt=0xc1f;m.data=units;m.len=12;assert(readout.consume(m,0x205e,now));
   m.fkt=0xc7a;m.data=scale;m.len=8;assert(readout.consume(m,0x205e,now));
   values[1]=i<60?static_cast<unsigned char>(20+i):84;
   m.fkt=0xc7b;m.data=values;m.len=2;assert(readout.consume(m,0x205e,now));
  }
  const uint64_t renderTime=i==84?now+301:now;
  const supra::FactorySportReadings r=readout.readings(renderTime);
  assert(i==84?(!r.powerValid&&!r.torqueValid):(r.powerValid&&r.torqueValid));
  supra::Config c;c.maxRpm=7000;c.shiftRpm=6500;c.thresholdsValidated=true;
  supra::Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;
  in.rpm.valid=true;in.rpm.value=i<60?1500+i*90:6700;in.rpm.at=renderTime;
  supra::HudCore core(c);supra::Frame f=core.update(in,renderTime).frame;
  supra::V2WideOptions o;o.nowMs=renderTime;o.simulated=true;o.performanceValidated=true;
  o.gearValidated=true;o.gear.valid=true;o.gear.value=3;o.gear.at=now;
  // Synthetic CCS messages AND explicit fixture focus, not live focus evidence.
  ctl.fkt=0xc46;ctl.data=rotary;ctl.len=8;++rotary[0];
  menu.feed(ctl,0x1234,0x205e,3,renderTime-4,true,true,true);
  ctl.fkt=0xc47;ctl.data=keys;ctl.len=7;keys[2]=0;
  menu.feed(ctl,0x1234,0x205e,3,renderTime-4,true,true,true);
  if(i==60||i==70){keys[2]=1;menu.feed(ctl,0x1234,0x205e,3,renderTime-3,true,true,true);assert(menu.visible());}
  ctl.fkt=0xc46;ctl.data=rotary;ctl.len=8;
  if(i==70){++rotary[0];++rotary[2];menu.feed(ctl,0x1234,0x205e,3,renderTime-2,true,true,true);}
  if(i==61||i==71){
   ++rotary[0];rotary[3]=1;menu.feed(ctl,0x1234,0x205e,3,renderTime-1,true,true,true);
   ++rotary[0];rotary[3]=0;assert(menu.feed(ctl,0x1234,0x205e,3,renderTime,true,true,true));
  }
  menu.tick(renderTime,true,true,true);menu.apply(o);
  // Only the selected factory hp and ft-lb enums match this renderer's labels.
  o.horsepower.valid=r.powerValid&&r.powerUnit==2;o.horsepower.value=r.power;o.horsepower.at=r.at;
  o.torqueLbFt.valid=r.torqueValid&&r.torqueUnit==2;o.torqueLbFt.value=r.torque;o.torqueLbFt.at=r.at;
  f.boostVisible=false; // No pressure input is manufactured by the sport route.
  const std::vector<unsigned char> pixels=supra::tachBitmapV2Wide(f,o);
  ::snprintf(path,sizeof(path),"%s/perf-%03u.bgra",argv[1],i);
  std::ofstream out(path,std::ios::binary);out.write((const char*)&pixels[0],pixels.size());if(!out)return 3;
  log<<i<<','<<renderTime<<','<<in.rpm.value<<','<<r.power<<','<<r.torque<<','<<r.powerValid<<','<<r.torqueValid<<','<<r.powerUnit<<','<<r.torqueUnit<<'\n';
 }
 return log?0:4;
}
