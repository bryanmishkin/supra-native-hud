// Emit the production in-memory graph for exact comparison to the already
// rendered receiver controls. Reads a validated private profile, never writes it.
#include "dual_display_contract.hpp"
#include <stdio.h>
static void emit(unsigned method,const supra::Bytes& b){printf("%u ",method);for(unsigned i=0;i<b.size();++i)printf("%02x",b[i]);puts("");}
int main(int argc,char**argv){if(argc!=3)return 64;supra::Profile p=supra::readProfile(argv[1]);bool hud=!strcmp(argv[2],"both");if(!hud&&strcmp(argv[2],"cluster"))return 64;
 emit(2,supra::clusterPresence());emit(3,supra::clusterDescriptor());p=supra::clusterProfile(p,hud);
 for(unsigned i=0;i<p.setup.size();++i)emit(p.setup[i].method,p.setup[i].body);
 puts("CLEANUP");for(unsigned i=0;i<p.cleanup.size();++i)emit(p.cleanup[i].method,p.cleanup[i].body);emit(8,supra::clusterRemoval());
}
