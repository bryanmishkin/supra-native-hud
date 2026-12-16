#include "lifecycle_gate.hpp"
#include <assert.h>
#include <stdio.h>
using supra::LifecycleGate;
static bool observe(LifecycleGate&g,unsigned generation,unsigned sequence,unsigned mode,unsigned result=0x202,unsigned bytes=4){
 unsigned char p[4]={(unsigned char)mode,(unsigned char)(mode>>8),(unsigned char)(mode>>16),(unsigned char)(mode>>24)};
 return g.notification(generation,sequence,0xc0000000U,result,p,bytes);
}
int main(){
 LifecycleGate g;assert(!g.permitsApplication());assert(!g.attach(0));assert(!observe(g,1,1,2));
 assert(g.attach(1));assert(!g.valid());assert(observe(g,1,1,2));assert(g.permitsApplication());
 assert(!g.attach(1));assert(!observe(g,1,1,6));assert(g.permitsApplication());
 assert(!g.notification(1,2,0xc0000001U,0x202,0,4));assert(g.permitsApplication());
 for(unsigned mode=0;mode<39;++mode){assert(observe(g,1,mode+2,mode));assert(g.valid());assert(g.permitsApplication()==(mode==2));}
 assert(observe(g,1,42,0xffffffffU));assert(!g.valid()&&!g.permitsApplication());
 assert(observe(g,1,43,2));assert(g.permitsApplication());
 assert(observe(g,1,44,2,0x203));assert(!g.permitsApplication());
 for(unsigned n=0;n<=8;++n){assert(observe(g,1,45+n,2,0x202,n));assert(g.permitsApplication()==(n==4));}
 assert(g.detach(1));assert(!g.permitsApplication());assert(!observe(g,1,100,2));
 assert(g.attach(2));assert(!observe(g,1,101,2));assert(!g.detach(1));assert(!g.permitsApplication());
 assert(observe(g,2,1,2));assert(g.permitsApplication());
 assert(observe(g,2,0xffffffffU,6));assert(!observe(g,2,0,2));assert(!g.permitsApplication());
 assert(g.attach(3));assert(observe(g,3,1,2));assert(g.permitsApplication());
 puts("lifecycle policy: mode range, invalidity, strict payload, generations, stale callbacks, sequence exhaustion passed");
}
