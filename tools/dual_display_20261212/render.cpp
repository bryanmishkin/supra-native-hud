// Component fixture only: no sockets, telemetry acquisition, target startup or
// Screen ownership. Uses the production metric registry/freshness definitions.
#include "cluster_dashboard.hpp"
#include <cstdlib>
#include <fcntl.h>
#include <unistd.h>
int main(int argc,char** argv){
 if(argc!=4){fprintf(stderr,"render NEW_BGRA LAYOUT(0..2) GENERATION(0..999)\n");return 2;}
 char *end=0;unsigned layout=strtoul(argv[2],&end,10);if(!end||*end||layout>2)return 2;
 unsigned gen=strtoul(argv[3],&end,10);if(!end||*end||gen>999)return 2;
 supra::ClusterDashboard c;c.mode=c.Independent;c.layout=layout;c.slots[0]=supra::MetricRpm;c.slots[1]=supra::MetricGear;c.slots[2]=supra::MetricSpeed;c.slots[3]=supra::MetricBoost;
 supra::ClusterSamples s;const double values[]={4200,18,258,320,3,215,194,14.2,65,101};
 for(unsigned i=0;i<supra::MetricCount;++i){s.value[i].valid=true;s.value[i].at=1000;s.value[i].value=values[i];s.value[i].factoryDiagnostics=true;}
 s.value[supra::MetricBoost].value=gen/10.;s.value[supra::MetricRpm].value=1000+gen*5;
 std::vector<unsigned char> p=supra::renderClusterDashboard(c,s,1000,true);
 int fd=open(argv[1],O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return 3;FILE* f=fdopen(fd,"wb");if(!f){close(fd);return 3;}bool ok=fwrite(&p[0],1,p.size(),f)==p.size();return fclose(f)||!ok?4:0;
}
