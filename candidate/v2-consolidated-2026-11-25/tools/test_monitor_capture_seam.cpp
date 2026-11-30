// Host-only direct Monitor integration test. No sockets are opened.
#define main supra_worker_main_unused
#include "../candidate/worker/tools/composite_worker.cpp"
#undef main
#include <cassert>
static void setup(Monitor& m){m.capture=new pcap_t;m.ownAddress=0x7f000001;m.port=65535;m.clusterAddress=0xa030c760;}
static void expectGuard(Monitor& m,const char* reason){bool threw=false;try{m.guard();}catch(const std::runtime_error& e){threw=true;assert(!strcmp(e.what(),reason));}assert(threw);}
int main(int argc,char** argv){
 assert(argc==2);unsetenv("SUPRA_TEST_FACTORY_TRIGGER");unsetenv("SUPRA_TEST_MONITOR_LOSS");
 std::ifstream f(argv[1],std::ios::binary);assert(f);unsigned count=0;
 for(;;){unsigned char n[4];f.read((char*)n,4);if(f.gcount()==0){assert(f.eof());break;}assert(f.gcount()==4);unsigned len=(unsigned(n[0])<<24)|(unsigned(n[1])<<16)|(unsigned(n[2])<<8)|n[3];assert(len>0&&len<=65535);std::vector<unsigned char> b(len);f.read((char*)&b[0],len);assert(f.gcount()==len);
  Monitor m;setup(m);m.capture->packets.push_back(b);expectGuard(m,"factory_activity_quiesced");assert(m.foreign&&!m.unhealthy&&m.packets==1);expectGuard(m,"factory_activity_quiesced");++count;
 }
 assert(count>0);
 {Monitor m;setup(m);m.guard();assert(!m.foreign&&!m.unhealthy&&m.packets==0);}
 {Monitor m;setup(m);m.capture->readFailure=true;expectGuard(m,"monitor_unknown_quiesced");assert(m.unhealthy);}
 {Monitor m;setup(m);m.capture->statsFailure=true;expectGuard(m,"monitor_unknown_quiesced");assert(m.unhealthy);}
 {Monitor m;setup(m);m.capture->drops=1;expectGuard(m,"monitor_unknown_quiesced");assert(m.unhealthy);}
 {Monitor m;setup(m);m.capture->packets.push_back(std::vector<unsigned char>(13,0));expectGuard(m,"monitor_unknown_quiesced");assert(m.unhealthy);}
 {Monitor m;setup(m);std::vector<unsigned char> arp(14,0);arp[12]=8;arp[13]=6;for(unsigned i=0;i<256;++i)m.capture->packets.push_back(arp);expectGuard(m,"monitor_unknown_quiesced");assert(m.unhealthy&&m.packets==256);}
 printf("%u archived changed packets through actual Monitor::guard; six monitor-state tests passed. No network or real pcap.\n",count);
 return 0;
}
