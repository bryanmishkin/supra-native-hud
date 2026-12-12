// Disposable QNX emulator rehearsal. Deliberately refuses the car's primary
// geometry; no diagnostics, RIC session, network connection or factory window.
#include "native_screen.hpp"
#include "cluster_dashboard.hpp"
#include <errno.h>
int main() {
    setvbuf(stdout,0,_IONBF,0);
    puts("DUAL_SCREEN_RENDER_BEGIN simulated=1");
    kombi::pip::corrected_screen::ScreenOutput out={0,0,0,0,"dual-emulator-rehearsal",1,0x0f000004};
    bool ok=out.inspect(1);
    void* displays[2]={0,0};int size[2]={0,0};
    ok=ok&&!screen_get_context_property_pv(out.context,60,displays)&&
        !screen_get_display_property_iv(displays[0],40,size)&&size[0]==1440&&size[1]==540;
    if(ok)ok=out.create();
    printf("DUAL_SCREEN_CREATED ok=%u errno=%d\n",unsigned(ok),errno);
    supra::ClusterDashboard c;c.mode=c.Independent;
    supra::ClusterSamples s;const double values[]={4200,18,258,320,3,215,194,14.2,65,101};
    for(unsigned i=0;i<supra::MetricCount;++i){s.value[i].valid=true;s.value[i].at=1000;s.value[i].value=values[i];s.value[i].factoryDiagnostics=true;}
    unsigned frames=0;
    for(unsigned i=0;ok&&i<30;++i){
        c.layout=i/10;s.value[supra::MetricBoost].value=18.+i/10.;
        std::vector<unsigned char> pixels=supra::renderClusterDashboard(c,s,1000,true);
        ok=out.present(&pixels[0],i+1,false);if(ok)++frames;
        printf("DUAL_SCREEN_POST index=%u ok=%u errno=%d\n",i,unsigned(ok),errno);
        usleep(100000);
    }
    bool closed=out.close();
    printf("DUAL_SCREEN_RENDER_END frames=%u ok=%u context_released=%u\n",frames,unsigned(ok),unsigned(closed));
    return ok&&closed?0:44;
}
