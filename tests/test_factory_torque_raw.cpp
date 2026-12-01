#include "factory_torque_raw.hpp"
#include <cassert>
#include <cstring>
int main(){
 nbt::most::View v;memset(&v,0,sizeof(v));unsigned char raw[]={0x01,0x23};v.varTag=2;v.src=0x5000;v.dst=0x205e;v.fblock=5;v.fkt=0xcd1;v.op=12;v.data=raw;v.len=2;
 supra::FactoryTorqueRaw s;assert(supra::decodeFactoryTorqueRaw(v,0x205e,100,s)&&s.valid&&s.raw==291&&s.at==100);
 v.fkt=0xcd0;assert(!supra::decodeFactoryTorqueRaw(v,0x205e,101,s)&&s.valid&&s.at==100);v.fkt=0xcd1;
 v.src=0x5001;assert(!supra::decodeFactoryTorqueRaw(v,0x205e,101,s));v.src=0x5000;
 v.dst++;assert(!supra::decodeFactoryTorqueRaw(v,0x205e,101,s));v.dst--;
 v.varVal=4;assert(!supra::decodeFactoryTorqueRaw(v,0x205e,101,s));v.varVal=0;
 v.op=15;assert(supra::decodeFactoryTorqueRaw(v,0x205e,101,s)&&!s.valid);v.op=12;
 v.len=1;assert(supra::decodeFactoryTorqueRaw(v,0x205e,102,s)&&!s.valid);v.len=3;assert(supra::decodeFactoryTorqueRaw(v,0x205e,102,s)&&!s.valid);v.len=2;
 raw[0]=0x10;raw[1]=0;assert(supra::decodeFactoryTorqueRaw(v,0x205e,103,s)&&!s.valid);
 raw[0]=0x0f;raw[1]=0xff;assert(supra::decodeFactoryTorqueRaw(v,0x205e,104,s)&&s.valid&&s.raw==4095);
 raw[0]=raw[1]=0;assert(supra::decodeFactoryTorqueRaw(v,0x205e,105,s)&&s.valid&&s.raw==0);
 v.data=0;assert(supra::decodeFactoryTorqueRaw(v,0x205e,106,s)&&!s.valid);
}
