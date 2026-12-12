#ifndef SUPRA_CLUSTER_DASHBOARD_HPP
#define SUPRA_CLUSTER_DASHBOARD_HPP
// Offline-qualified component. Not enabled by the installed HUD or menu.
#include "display_metrics.hpp"
#include <vector>
#include <cstdio>
#include <cstring>
#include <cmath>
namespace supra {
struct ClusterDashboard {
 enum { Width=460, Height=237, Slots=4 };
 enum Layout { Performance, Health, Custom };
 enum Mode { Mirror, Independent, FactoryOnly };
 unsigned mode,layout,slots[Slots];
 ClusterDashboard():mode(Mirror),layout(Performance){slots[0]=MetricBoost;slots[1]=MetricPower;slots[2]=MetricTorque;slots[3]=MetricOil;}
 bool valid()const{if(mode>FactoryOnly||layout>Custom)return false;for(unsigned i=0;i<Slots;++i)if(slots[i]>=MetricCount)return false;return true;}
 unsigned metric(unsigned i)const {
  static const unsigned performance[]={MetricBoost,MetricPower,MetricTorque,MetricOil};
  static const unsigned health[]={MetricOil,MetricCoolant,MetricVoltage,MetricBarometer};
  return i<Slots?(layout==Performance?performance[i]:layout==Health?health[i]:slots[i]):unsigned(MetricCount);
 }
 // The stock road bitmap mirrors. Do not silently substitute Mirror for a
 // requested HUD-on/cluster-FactoryOnly combination.
 bool permitted(bool hudEnabled)const{return valid()&&!(hudEnabled&&mode==FactoryOnly);}
};
struct ClusterSamples { Sample value[MetricCount]; };
namespace cluster_pixels {
inline const char* glyph(char c){
 static const char* digits[]={"111101101101111","010110010010111","111001111100111","111001111001111","101101111001001","111100111001111","111100111101111","111001001001001","111101111101111","111101111001111"};
 if(c>='0'&&c<='9')return digits[c-'0'];
 switch(c){
 case 'A':return "010101111101101";case 'B':return "110101110101110";
 case 'C':return "111100100100111";case 'D':return "110101101101110";
 case 'E':return "111100110100111";case 'F':return "111100110100100";
 case 'G':return "111100101101111";case 'H':return "101101111101101";
 case 'I':return "111010010010111";case 'K':return "101101110101101";
 case 'L':return "100100100100111";case 'M':return "101111111101101";
 case 'N':return "101111111111101";case 'O':return "111101101101111";
 case 'P':return "111101111100100";case 'Q':return "111101101111001";
 case 'R':return "110101110101101";case 'S':return "111100111001111";
 case 'T':return "111010010010010";case 'U':return "101101101101111";
 case 'V':return "101101101101010";case 'W':return "101101111111101";
 case 'Y':return "101101010010010";case '-':return "000000111000000";
 case '.':return "000000000000010";default:return "000000000000000";
 }
}
inline void rect(std::vector<unsigned char>& p,int x,int y,int w,int h,unsigned r,unsigned g,unsigned b){
 for(int yy=y;yy<y+h;++yy)for(int xx=x;xx<x+w;++xx)if(xx>=0&&yy>=0&&xx<ClusterDashboard::Width&&yy<ClusterDashboard::Height){unsigned at=(yy*ClusterDashboard::Width+xx)*4;p[at]=b;p[at+1]=g;p[at+2]=r;}
}
inline void text(std::vector<unsigned char>& p,const char* s,int cx,int y,int scale,unsigned r,unsigned g,unsigned b){
 int len=int(strlen(s)),x=cx-(len*4-1)*scale/2;
 for(int i=0;i<len;++i)for(int yy=0;yy<5;++yy)for(int xx=0;xx<3;++xx)if(glyph(s[i])[yy*3+xx]=='1')rect(p,x+(i*4+xx)*scale,y+yy*scale,scale,scale,r,g,b);
}
inline bool fresh(unsigned id,const Sample& s,uint64_t now){return id<MetricCount&&s.valid&&s.value==s.value&&fabs(s.value)<100000&&now>=s.at&&now-s.at<=metricFreshnessMs(id,s.factoryDiagnostics);}
inline bool value(unsigned id,const Sample& s,uint64_t now,char* out,size_t n){
 if(!fresh(id,s,now)){snprintf(out,n,"--");return false;}
 if(id==MetricGear){if(s.value!=floor(s.value)||s.value< -3||s.value>8){snprintf(out,n,"--");return false;}if(s.value==-3)snprintf(out,n,"D");else if(s.value==-2)snprintf(out,n,"P");else if(s.value==-1)snprintf(out,n,"R");else if(s.value==0)snprintf(out,n,"N");else snprintf(out,n,"%.0f",s.value);}
 else if(id==MetricBoost||id==MetricVoltage)snprintf(out,n,"%.1f",s.value);
 else snprintf(out,n,"%.0f",s.value);
 if(strlen(out)>5){snprintf(out,n,"--");return false;}return true;
}
}
inline std::vector<unsigned char> renderClusterDashboard(const ClusterDashboard& c,const ClusterSamples& s,uint64_t now,bool simulated){
 std::vector<unsigned char> p(ClusterDashboard::Width*ClusterDashboard::Height*4,0);for(unsigned i=3;i<p.size();i+=4)p[i]=255;
 if(!c.valid()||c.mode!=ClusterDashboard::Independent)return p;
 using namespace cluster_pixels;
 text(p,simulated?"SIMULATED":c.layout==0?"PERFORMANCE":c.layout==1?"VEHICLE HEALTH":"CUSTOM",230,12,3,110,190,210);
 for(unsigned i=0;i<4;++i){unsigned id=c.metric(i);int cx=i%2?345:115,y=i/2?145:55;char number[24];bool valid=value(id,s.value[id],now,number,sizeof(number));
  text(p,number,cx,y,7,valid?255:125,valid?255:125,valid?255:125);
  text(p,metricDefinition(id).label,cx,y+43,3,110,190,210);
 }
 return p;
}
}
#endif
