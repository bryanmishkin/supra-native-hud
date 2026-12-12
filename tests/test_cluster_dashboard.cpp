#include "cluster_dashboard_preference.hpp"
#include <cassert>
#include <limits>
#include <time.h>
using namespace supra;
int main(int argc,char** argv){
 assert(argc==2);std::string file=std::string(argv[1])+"/cluster-settings";
 ClusterDashboard c;assert(readClusterDashboard(file.c_str(),c)&&c.mode==c.Mirror);
 c.mode=c.Independent;c.layout=c.Custom;c.slots[0]=MetricGear;c.slots[1]=MetricVoltage;c.slots[2]=MetricCoolant;c.slots[3]=MetricBoost;
 assert(writeClusterDashboard(file.c_str(),c));ClusterDashboard d;assert(readClusterDashboard(file.c_str(),d)&&encodeClusterDashboard(d)==encodeClusterDashboard(c));
 c.mode=c.FactoryOnly;assert(!c.permitted(true)&&c.permitted(false));c.mode=99;assert(!c.valid()&&!writeClusterDashboard(file.c_str(),c));
 Sample s;s.valid=true;s.at=1000;s.value=18.2;s.factoryDiagnostics=true;char b[24];
 assert(cluster_pixels::value(MetricBoost,s,1400,b,sizeof(b))&&!strcmp(b,"18.2"));
 assert(!cluster_pixels::value(MetricBoost,s,1401,b,sizeof(b))&&!strcmp(b,"--"));
 assert(!cluster_pixels::value(MetricBoost,s,999,b,sizeof(b)));
 s.value=std::numeric_limits<double>::quiet_NaN();assert(!cluster_pixels::value(MetricBoost,s,1000,b,sizeof(b)));
 s.value=std::numeric_limits<double>::infinity();assert(!cluster_pixels::value(MetricBoost,s,1000,b,sizeof(b)));
 s.value=-1;assert(cluster_pixels::value(MetricGear,s,1000,b,sizeof(b))&&!strcmp(b,"R"));
 s.value=0;assert(cluster_pixels::value(MetricGear,s,1000,b,sizeof(b))&&!strcmp(b,"N"));
 s.value=2.5;assert(!cluster_pixels::value(MetricGear,s,1000,b,sizeof(b)));
 ClusterSamples samples;samples.value[MetricGear]=s;d.mode=d.Independent;
 std::vector<unsigned char> original=renderClusterDashboard(d,samples,1000,true);
 samples.value[MetricGear].value=3;std::vector<unsigned char> changed=renderClusterDashboard(d,samples,1000,true);assert(original!=changed);
 samples.value[MetricGear].at=0;assert(renderClusterDashboard(d,samples,1000,true)==original);
 assert(original.size()==ClusterDashboard::Width*ClusterDashboard::Height*4);
 // Reject a symlink, a writable record and a truncated record, preserving state.
 std::string link=file+"-link";assert(!symlink(file.c_str(),link.c_str()));assert(!readClusterDashboard(link.c_str(),d));unlink(link.c_str());
 chmod(file.c_str(),0666);assert(!readClusterDashboard(file.c_str(),d));chmod(file.c_str(),0600);
 FILE* f=fopen(file.c_str(),"wb");fputs("SUPRA-CLUSTER-1\nmode=1\n",f);fclose(f);assert(!readClusterDashboard(file.c_str(),d)&&!writeClusterDashboard(file.c_str(),d));
 unlink(file.c_str());
 clock_t start=clock();for(unsigned i=0;i<1000;++i){std::vector<unsigned char> image=renderClusterDashboard(d,samples,1000,true);assert(image.size()==original.size());}
 printf("{\"component_checks\":\"passed\",\"render_count\":1000,\"cpu_ms_per_frame\":%.6f,\"scope\":\"host component only; no native menu or telemetry acquisition\"}\n",1000.*double(clock()-start)/CLOCKS_PER_SEC/1000.);
}
