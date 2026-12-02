#include "factory_sport_values.hpp"
#include <cassert>
#include <cstring>
int main(){
 nbt::most::View m;memset(&m,0,sizeof(m));unsigned char data[9]={12,13,0x12,0x34,1,0x23,0xab,0xcd,0};
 m.varTag=2;m.src=0x5000;m.dst=0x205e;m.fblock=5;m.op=12;m.fkt=0xc7b;m.data=data;m.len=2;
 supra::FactorySportValues v;
 for(unsigned a=0;a<256;++a)for(unsigned b=0;b<256;++b){
  data[0]=a;data[1]=b;assert(supra::decodeFactorySportValues(m,0x205e,42,v));
  assert(v.torquePercent==a&&v.powerPercent==b&&v.torqueValid==(a<=100)&&v.powerValid==(b<=100)&&v.at==42);
 }
 data[0]=data[1]=50;supra::decodeFactorySportValues(m,0x205e,43,v);
 m.src++;assert(!supra::decodeFactorySportValues(m,0x205e,44,v)&&v.at==43&&v.powerValid);m.src--;
 m.dst++;assert(!supra::decodeFactorySportValues(m,0x205e,44,v));m.dst--;
 m.inst=1;assert(!supra::decodeFactorySportValues(m,0x205e,44,v));m.inst=0;
 m.varVal=4;assert(!supra::decodeFactorySportValues(m,0x205e,44,v));m.varVal=0;
 m.op=15;assert(supra::decodeFactorySportValues(m,0x205e,44,v)&&!v.torqueValid&&!v.powerValid);m.op=12;
 for(unsigned n=0;n<=3;++n)if(n!=2){m.len=n;assert(supra::decodeFactorySportValues(m,0x205e,44,v)&&!v.powerValid);}m.len=2;
 m.data=0;assert(supra::decodeFactorySportValues(m,0x205e,44,v)&&!v.torqueValid);m.data=data;
 supra::FactorySportScaling s;m.fkt=0xc7a;m.len=8;data[0]=12;data[1]=13;
 assert(supra::decodeFactorySportScaling(m,0x205e,45,s)&&s.valid&&s.codeA==12&&s.codeB==13&&s.metadataA==0x12&&s.metadataB==0x34&&s.metadataC==0x123&&s.metadataD==0xabcd&&s.at==45);
 for(unsigned n=0;n<=9;++n)if(n!=8){m.len=n;assert(supra::decodeFactorySportScaling(m,0x205e,46,s)&&!s.valid);}m.len=8;
 data[0]=16;assert(supra::decodeFactorySportScaling(m,0x205e,46,s)&&!s.valid);data[0]=12;data[1]=255;
 assert(supra::decodeFactorySportScaling(m,0x205e,46,s)&&!s.valid);data[1]=13;
 m.op=15;assert(supra::decodeFactorySportScaling(m,0x205e,46,s)&&!s.valid);m.op=12;
 m.data=0;assert(supra::decodeFactorySportScaling(m,0x205e,46,s)&&!s.valid);

 unsigned char units[13]={0};m.data=units;m.len=12;m.fkt=0xc1f;
 supra::FactorySportUnits u;const unsigned maxima[12]={255,31,3,3,7,7,3,7,3,15,15,15};
 for(unsigned field=0;field<12;++field)for(unsigned raw=0;raw<256;++raw){
  memset(units,0,sizeof(units));units[field]=raw;
  assert(supra::decodeFactorySportUnits(m,0x205e,50,u));
  assert(u.valid==(raw<=maxima[field]));
 }
 for(unsigned power=0;power<16;++power)for(unsigned torque=0;torque<16;++torque){
  memset(units,0,sizeof(units));units[9]=power;units[10]=torque;
  assert(supra::decodeFactorySportUnits(m,0x205e,51,u)&&u.valid);
  assert(u.power==power&&u.torque==torque&&u.at==51);
  assert(u.powerValid==(power==1||power==2));assert(u.torqueValid==(torque>=1&&torque<=3));
 }
 for(unsigned n=0;n<=13;++n)if(n!=12){m.len=n;assert(supra::decodeFactorySportUnits(m,0x205e,52,u)&&!u.valid&&!u.powerValid&&!u.torqueValid);}
 m.len=12;units[9]=2;units[10]=2;supra::decodeFactorySportUnits(m,0x205e,53,u);
 m.src++;assert(!supra::decodeFactorySportUnits(m,0x205e,54,u)&&u.valid&&u.at==53);m.src--;
 m.op=15;assert(supra::decodeFactorySportUnits(m,0x205e,54,u)&&!u.valid&&!u.powerValid&&!u.torqueValid);m.op=12;
 m.data=0;assert(supra::decodeFactorySportUnits(m,0x205e,54,u)&&!u.valid);
}
