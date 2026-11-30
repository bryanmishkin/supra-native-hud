#include "navigation_guard.hpp"
namespace supra {
static unsigned u16(const unsigned char* p){return (unsigned(p[0])<<8)|p[1];}
static unsigned u32(const unsigned char* p){return (unsigned(p[0])<<24)|(unsigned(p[1])<<16)|(unsigned(p[2])<<8)|p[3];}
// Exact observed transport cookies; complete repeated cookies only. Partial or
// coalesced-with-data packets revoke conservatively. Inbound cookie is verified
// only on the two additional factory-owned routes; the original 30502 behavior
// is unchanged. No observation here can grant permission or clear a warning.
static bool exactCookies(const unsigned char* p,unsigned payload,bool inbound){
 const unsigned char out[]={255,255,0,0,0,0,0,8,222,173,190,239,1,1,1,0};
 const unsigned char in[]={255,255,128,0,0,0,0,8,222,173,190,239,1,1,2,0};
 const unsigned char* cookie=inbound?in:out;
 if(!payload||payload%16)return false;
 for(unsigned i=0;i<payload;++i)if(p[i]!=cookie[i%16])return false;
 return true;
}
Traffic classifyTraffic(const unsigned char* b,size_t n,size_t wire,unsigned ownIp,unsigned ownPort,unsigned clusterIp){
 if(!b||n!=wire||n<14)return UnknownTraffic;
 unsigned type=u16(b+12),off=14;
 for(unsigned i=0;i<2 && (type==0x8100||type==0x88a8);++i){if(n<off+4)return UnknownTraffic;type=u16(b+off+2);off+=4;}
 if(type!=0x800)return type==0x8100||type==0x88a8?UnknownTraffic:IgnoreTraffic;
 if(n<off+20||(b[off]>>4)!=4)return UnknownTraffic;
 unsigned ihl=(b[off]&15)*4,total=u16(b+off+2);
 if(ihl<20||total<ihl||off+total>n)return UnknownTraffic;
 bool outbound=u32(b+off+16)==clusterIp,inbound=u32(b+off+12)==clusterIp;
 if((!outbound&&!inbound)||b[off+9]!=6)return IgnoreTraffic;
 // A fragment cannot be proven to belong to an irrelevant port. Revoke on
 // ambiguous traffic to/from this observed cluster endpoint, not on other ECUs.
 if(u16(b+off+6)&0x3fff)return UnknownTraffic;
 if(total<ihl+20)return UnknownTraffic;
 unsigned tcp=off+ihl,thl=(b[tcp+12]>>4)*4;
 if(thl<20||total<ihl+thl)return UnknownTraffic;
 unsigned sport=u16(b+tcp),dport=u16(b+tcp+2);
 bool original=outbound&&dport==30502;
 bool extraOut=outbound&&(dport==30501||dport==30503);
 bool extraIn=inbound&&(sport==30501||sport==30503);
 if(!original&&!extraOut&&!extraIn)return IgnoreTraffic;
 unsigned payload=total-ihl-thl;
 if(!payload)return IgnoreTraffic;
 // Only the original owned 30502 flow can be classified as OwnTraffic.
 // Additional routes are factory-only, and never eligible for BGSAFE credits.
 if(original){
  if(exactCookies(b+tcp+thl,payload,false))return IgnoreTraffic;
  if(sport==ownPort&&u32(b+off+12)==ownIp)return OwnTraffic;
  return FactoryTraffic;
 }
 // Ambiguous self-addressed direction is not a recognized transport cookie.
 if(extraOut&&extraIn)return FactoryTraffic;
 if(exactCookies(b+tcp+thl,payload,extraIn))return IgnoreTraffic;
 return FactoryTraffic;
}
}
