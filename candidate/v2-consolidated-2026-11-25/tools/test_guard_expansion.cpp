#include "navigation_guard.hpp"
#include "background_traffic.hpp"
#include <cassert>
#include <cstdio>
#include <vector>
using namespace supra;
typedef std::vector<unsigned char> Bytes;
static const unsigned CLUSTER=0xa030c760,HU=0xa030c777,OTHER=0xa030c761;
static const unsigned OWNPORT=65000;
static void w16(Bytes& b,unsigned p,unsigned x){b[p]=x>>8;b[p+1]=x;}
static void w32(Bytes& b,unsigned p,unsigned x){b[p]=x>>24;b[p+1]=x>>16;b[p+2]=x>>8;b[p+3]=x;}
static Bytes frame(unsigned src,unsigned dst,unsigned sp,unsigned dp,const Bytes& data,bool vlan=false){
 unsigned off=vlan?18:14;Bytes b(off+40,0);w16(b,12,vlan?0x8100:0x800);if(vlan)w16(b,16,0x800);
 b[off]=0x45;w16(b,off+2,40+data.size());b[off+9]=6;w32(b,off+12,src);w32(b,off+16,dst);
 w16(b,off+20,sp);w16(b,off+22,dp);b[off+32]=0x50;b.insert(b.end(),data.begin(),data.end());return b;
}
static unsigned cases=0;
static void test(const Bytes& b,Traffic expected){++cases;assert(classifyTraffic(&b[0],b.size(),b.size(),HU,OWNPORT,CLUSTER)==expected);}
int main(){
 const unsigned char oc[]={255,255,0,0,0,0,0,8,222,173,190,239,1,1,1,0};
 const unsigned char ic[]={255,255,128,0,0,0,0,8,222,173,190,239,1,1,2,0};
 Bytes out(oc,oc+16),in(ic,ic+16),payload(1,0),empty;
 for(unsigned port=30501;port<=30503;++port){
  bool extra=port!=30502;
  for(unsigned tag=0;tag<2;++tag){
   test(frame(HU,CLUSTER,OWNPORT,port,payload,tag),extra?FactoryTraffic:OwnTraffic);
   test(frame(HU,CLUSTER,OWNPORT+1,port,payload,tag),FactoryTraffic);
   test(frame(CLUSTER,HU,port,OWNPORT,payload,tag),extra?FactoryTraffic:IgnoreTraffic);
   test(frame(HU,OTHER,OWNPORT,port,payload,tag),IgnoreTraffic);
   test(frame(OTHER,HU,port,OWNPORT,payload,tag),IgnoreTraffic);
   test(frame(HU,CLUSTER,OWNPORT,port,empty,tag),IgnoreTraffic);
   test(frame(CLUSTER,HU,port,OWNPORT,empty,tag),IgnoreTraffic);
   test(frame(HU,CLUSTER,OWNPORT+1,port,out,tag),IgnoreTraffic);
   test(frame(CLUSTER,HU,port,OWNPORT,in,tag),IgnoreTraffic);
   test(frame(HU,CLUSTER,OWNPORT+1,port,in,tag),FactoryTraffic);
   test(frame(CLUSTER,HU,port,OWNPORT,out,tag),extra?FactoryTraffic:IgnoreTraffic);
   Bytes both=out;both.insert(both.end(),out.begin(),out.end());test(frame(HU,CLUSTER,OWNPORT+1,port,both,tag),IgnoreTraffic);
   both=in;both.insert(both.end(),in.begin(),in.end());test(frame(CLUSTER,HU,port,OWNPORT,both,tag),IgnoreTraffic);
   for(unsigned n=1;n<16;++n){
    Bytes partial(out.begin(),out.begin()+n);test(frame(HU,CLUSTER,OWNPORT+1,port,partial,tag),FactoryTraffic);
    partial.assign(in.begin(),in.begin()+n);test(frame(CLUSTER,HU,port,OWNPORT,partial,tag),extra?FactoryTraffic:IgnoreTraffic);
   }
   for(unsigned n=0;n<16;++n){
    Bytes bad=out;bad[n]^=1;test(frame(HU,CLUSTER,OWNPORT+1,port,bad,tag),FactoryTraffic);
    bad=in;bad[n]^=1;test(frame(CLUSTER,HU,port,OWNPORT,bad,tag),extra?FactoryTraffic:IgnoreTraffic);
   }
   Bytes f=frame(CLUSTER,HU,port,OWNPORT,payload,tag);unsigned off=tag?18:14;
   f[off+6]=0x20;test(f,UnknownTraffic);
   f=frame(HU,CLUSTER,OWNPORT+1,port,payload,tag);f[off+6]=0x20;test(f,UnknownTraffic);
   f=frame(HU,CLUSTER,OWNPORT+1,port,payload,tag);f[off+32]=0x40;test(f,UnknownTraffic);
   f=frame(CLUSTER,HU,port,OWNPORT,payload,tag);f[off+32]=0x40;test(f,UnknownTraffic);
   f=frame(HU,CLUSTER,OWNPORT+1,port,payload,tag);
   for(unsigned n=0;n<f.size();++n){++cases;assert(classifyTraffic(&f[0],n,f.size(),HU,OWNPORT,CLUSTER)==UnknownTraffic);}
  }
 }
 // Additional factory paths may never borrow the original 30502 preauthorization.
 BackgroundTraffic credits;Bytes b=frame(HU,CLUSTER,OWNPORT+1,30501,payload);
 ++cases;assert(!credits.consume(&b[0],b.size(),b.size()));
 b=frame(CLUSTER,HU,30503,OWNPORT,payload);++cases;assert(!credits.consume(&b[0],b.size(),b.size()));
 std::printf("%u guard expansion assertions passed\n",cases);
}
