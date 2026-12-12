#ifndef SUPRA_DUAL_DISPLAY_CONTRACT_HPP
#define SUPRA_DUAL_DISPLAY_CONTRACT_HPP
// Shared local process contract. Never sent to a vehicle network service.
#include "cluster_dashboard_preference.hpp"
#include "display_profile.hpp"
#include "standalone_wire.hpp"
#include <cstring>
#include <stdexcept>
namespace supra {
inline const char* clusterPreferencePath(){const char* p=getenv("SUPRA_CLUSTER_DISPLAY_FILE");return p?p:"/var/opt/supra-hud/v1/cluster-display";}
inline const char* hudPreferencePath(){const char* p=getenv("SUPRA_DUAL_HUD_FILE");return p?p:"/var/opt/supra-hud/v1/dashboard-mode";}
struct DualDisplayConfiguration {
 ClusterDashboard cluster;bool hud,valid;
 DualDisplayConfiguration():hud(true),valid(false){}
 void read(){int h=dashboardPreference(hudPreferencePath());hud=h==1;valid=h>=0&&readClusterDashboard(clusterPreferencePath(),cluster)&&cluster.permitted(hud);}
 bool independent()const{return valid&&cluster.mode==ClusterDashboard::Independent;}
 bool active()const{return valid&&(hud||independent());}
 bool sameOwnership(const DualDisplayConfiguration& b)const{return valid==b.valid&&hud==b.hud&&cluster.mode==b.cluster.mode;}
};
inline unsigned metricDemand(const DisplayProfile& p){unsigned mask=0;for(unsigned i=0;i<5;++i)if(p.slots[i]<MetricCount)mask|=1U<<p.slots[i];return mask;}
inline unsigned clusterMetricDemand(const ClusterDashboard& p){unsigned mask=0;if(p.valid()&&p.mode==ClusterDashboard::Independent)for(unsigned i=0;i<4;++i)mask|=1U<<p.metric(i);return mask;}
struct ClusterMessage {
 enum {Version=1,Update=1,Stop=2};
 uint32_t version,kind,sequence,reserved;uint64_t sentAt;
 ClusterDashboard settings;ClusterSamples samples;
 ClusterMessage():version(Version),kind(Update),sequence(0),reserved(0),sentAt(0){}
 bool valid(uint64_t t)const{
  for(unsigned i=0;i<MetricCount;++i)if(*(const unsigned char*)&samples.value[i].valid>1||*(const unsigned char*)&samples.value[i].factoryDiagnostics>1)return false;
  return version==Version&&!reserved&&sequence&&kind==Update&&settings.valid()&&settings.mode==ClusterDashboard::Independent&&t>=sentAt&&t-sentAt<=500;
 }
};
struct ClusterReply {
 enum {Version=1,Ready=1,Stopped=2,Failed=3};
 uint32_t version,state,clean,posts;
};
enum {ClusterResource=0x02000004,ClusterDetail=0x07000004};
inline Bytes clusterPresence(){Bytes b;put32(b,200);put32(b,ClusterResource);b.push_back(2);return b;}
inline Bytes clusterRemoval(){Bytes b;put32(b,200);put32(b,ClusterResource);return b;}
inline Bytes clusterDescriptor(){Bytes b;put32(b,200);put32(b,ClusterResource);b.push_back(2);put32(b,11);put32(b,3);put32(b,ClusterResource);b.push_back(2);b.push_back(460>>8);b.push_back(460&255);b.push_back(0);b.push_back(237);b.push_back(0);b.push_back(0);return b;}
inline Command clusterDetail(bool populated){Command c;c.method=11;put32(c.body,200);put32(c.body,ClusterDetail);c.body.push_back(7);put32(c.body,populated?54:0);put32(c.body,populated?6:0);if(populated){c.body.resize(71,0);set32(c.body,17,ClusterDetail);c.body[21]=7;c.body[22]=1;set32(c.body,35,ClusterResource);set32(c.body,67,0xffffffffU);}return c;}
// Operates only after the unchanged strict SHP1 parser accepted the original
// profile. All mutations are owned in-memory command copies, never file edits.
inline Profile clusterProfile(const Profile& original,bool hud){
 if(original.setup.size()!=10||original.cleanup.size()!=7)throw std::runtime_error("dual profile shape");
 Profile p=original;
 if(p.setup[1].body.size()!=59||p.setup[2].body.size()<48||p.setup[5].body.size()!=62)throw std::runtime_error("dual profile fields");
 // Retained, receiver-demonstrated close-detail stage: threshold1000m, distance69m.
 const unsigned char threshold[]={0x40,0x8f,0x40,0,0,0,0,0},distance[]={0x40,0x51,0x40,0,0,0,0,0};
 memcpy(&p.setup[1].body[38],threshold,8);memcpy(&p.setup[2].body[23],distance,8);
 set32(p.setup[5].body,42,ClusterDetail);if(!hud)set32(p.setup[5].body,34,0xffffffffU);
 p.setup.insert(p.setup.begin()+5,clusterDetail(true));
 if(!hud)p.setup.erase(p.setup.begin()+4);
 p.cleanup.insert(p.cleanup.begin()+4,clusterDetail(false));
 return p;
}
}
#endif
