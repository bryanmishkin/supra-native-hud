// Actual worker frame path with a recording feed boundary, no network.
#define main unused_worker_main
#define setFactorySportDemand recordDemand
#include "../tools/supra_standalone.cpp"
#undef setFactorySportDemand
#undef main
#include <cassert>
static bool recorded=false;
namespace supra {void recordDemand(bool wanted){recorded=wanted;}}
static void put(const std::string&p,const char*b){FILE*f=fopen(p.c_str(),"w");assert(f);assert(fputs(b,f)>=0);assert(!fclose(f));assert(!chmod(p.c_str(),0600));}
static void check(bool expected){frame(4200,now(),true,0,0,true,true);assert(recorded==expected);}
int main(){
 char p[]="/tmp/dual-demand-XXXXXX";assert(mkdtemp(p));std::string root=p;
 setenv("SUPRA_CLUSTER_DISPLAY_FILE",(root+"/cluster").c_str(),1);setenv("SUPRA_DUAL_HUD_FILE",(root+"/hud").c_str(),1);setenv("SUPRA_V23_STYLE_FILE",(root+"/style").c_str(),1);put(root+"/hud","on\n");put(root+"/style","5\n");
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=1\nlayout=0\nslots=0,1,2,3\n");check(true);
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=0\nlayout=0\nslots=0,1,2,3\n");check(false);
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=1\nlayout=2\nslots=4,4,4,2\n");check(true);
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=1\nlayout=2\nslots=4,4,4,3\n");check(true);
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=1\nlayout=2\nslots=4,4,4,4\n");check(false);
 put(root+"/cluster","invalid\n");check(false);
 put(root+"/cluster","SUPRA-CLUSTER-1\nmode=0\nlayout=0\nslots=0,1,2,3\n");put(root+"/style","1\n");usleep(600000);check(true);
 unlink((root+"/cluster").c_str());unlink((root+"/hud").c_str());unlink((root+"/style").c_str());rmdir(p);puts("PASS 7 actual-frame sport-demand cases: independent performance, HP/TQ custom, minimal Mirror, invalid, ordinary HUD");
}
