#include "factory_sport_readings.hpp"
#include <cassert>
#include <cstring>
#include <cmath>
struct Fixture {
 supra::FactorySportReadout reader;nbt::most::View m;
 unsigned char u[12],s[8],v[2];
 Fixture(){memset(&m,0,sizeof(m));memset(u,0,12);memset(s,0,8);u[9]=u[10]=2;s[0]=s[1]=4;v[0]=v[1]=80;m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.op=12;}
 void send(unsigned f,uint64_t time){m.fkt=f;m.data=f==0xc1f?u:f==0xc7a?s:v;m.len=f==0xc1f?12:f==0xc7a?8:2;assert(reader.consume(m,0x205e,time));}
 void ready(){send(0xc1f,100);send(0xc7a,101);send(0xc7b,102);}
};
int main(){
 Fixture f;f.ready();supra::FactorySportReadings r=f.reader.readings(102);
 assert(r.powerValid&&r.torqueValid&&r.power==320&&r.torque==320&&r.powerUnit==2&&r.torqueUnit==2);
 assert(f.reader.readings(402).powerValid&&!f.reader.readings(403).powerValid&&!f.reader.readings(101).powerValid);
 // All scales and percentages, including independent unavailable scales.
 for(unsigned p=0;p<16;++p)for(unsigned t=0;t<16;++t)for(unsigned n=0;n<=100;++n){
  Fixture a;a.s[0]=t;a.s[1]=p;a.v[0]=a.v[1]=n;a.ready();r=a.reader.readings(102);
  unsigned ps=p<12?(p+1)*80:p==12?120:p==13?200:0;
  unsigned ts=t<12?(t+1)*80:t==12?120:t==13?200:t==14?40:0;
  assert(r.powerValid==(ps!=0)&&r.torqueValid==(ts!=0));
  if(ps)assert(std::fabs(r.power-n*ps/100.)<1e-9);
  if(ts)assert(std::fabs(r.torque-n*ts/100.)<1e-9);
 }
 // Unit change requires a new scale and a new value, in that order.
 f.u[9]=1;f.send(0xc1f,110);assert(!f.reader.readings(110).powerValid);
 f.send(0xc7b,111);assert(!f.reader.readings(111).powerValid);
 f.send(0xc7a,112);assert(!f.reader.readings(112).powerValid);
 f.send(0xc7b,113);assert(f.reader.readings(113).powerValid&&f.reader.readings(113).powerUnit==1);
 // Repeated identical configuration does not interrupt fresh values.
 f.send(0xc1f,114);f.send(0xc7a,115);assert(f.reader.readings(115).powerValid);
 f.s[1]=5;f.send(0xc7a,116);assert(!f.reader.readings(116).powerValid);
 f.send(0xc7b,117);assert(f.reader.readings(117).power==384);
 // Invalid percentages affect only their respective readout.
 f.v[0]=255;f.send(0xc7b,118);r=f.reader.readings(118);assert(r.powerValid&&!r.torqueValid);
 f.m.op=15;f.send(0xc7a,119);assert(!f.reader.readings(119).powerValid);f.m.op=12;
 f.send(0xc7b,120);assert(!f.reader.readings(120).powerValid);
 // Reversal, explicit reset and configuration expiry invalidate output.
 f.send(0xc7a,121);f.send(0xc7b,122);assert(f.reader.readings(122).powerValid);
 f.send(0xc7b,121);assert(!f.reader.readings(122).powerValid);
 f.reader.reset();f.ready();f.send(0xc7b,5100);assert(f.reader.readings(5100).powerValid);
 f.send(0xc7b,5101);assert(!f.reader.readings(5101).powerValid);
 Fixture a;a.send(0xc7a,100);a.send(0xc7b,101);assert(!a.reader.readings(101).powerValid);
}
