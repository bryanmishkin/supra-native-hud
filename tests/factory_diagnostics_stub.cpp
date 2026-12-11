// Disclosed modeled MOST provider for full host-worker tests. Real feed callback
// and routing code has its separate test_factory_diagnostics.cpp qualification.
#include "factory_diagnostics.hpp"
#include <time.h>
#include <unistd.h>
#include <cstdlib>
#include <cstring>
#include <cstdio>
namespace supra {
static uint64_t clockMs(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return uint64_t(t.tv_sec)*1000+t.tv_nsec/1000000;}
static unsigned requests=0;
bool factoryDiagnosticAvailable(){const char* lost=getenv("SUPRA_TEST_FACTORY_LOST_AFTER");return !getenv("SUPRA_TEST_NO_FACTORY_DIAGNOSTICS")&&(!lost||requests<unsigned(atoi(lost)));}
FactoryDiagnosticStatus factoryDiagnosticStatus(){FactoryDiagnosticStatus s;if(factoryDiagnosticAvailable()){s.provider=s.connected=0x1002;s.self=0x205e;s.admitted=true;}return s;}
bool factoryDiagnosticRead(const unsigned char*p,size_t n,uint64_t deadline,std::vector<unsigned char>& out,FactoryDiagnosticObservation* observation){
 if(observation)*observation=FactoryDiagnosticObservation();if(!factoryDiagnosticAvailable())return false;
 FactoryDiagnosticState s;s.route(0x1002);s.connected=0x1002;s.self=0x205e;s.admitted=true;out.clear();
 if(!s.begin(p,n,deadline,clockMs()))return false;nbt::most::Msg m;if(!s.take(clockMs(),m))return false;
 ++requests;
 const bool measured=getenv("SUPRA_TEST_FACTORY_MEASURED_TIMING")!=0;
 const char* delay=getenv("SUPRA_TEST_FACTORY_DIAGNOSTIC_DELAY_MS");
 unsigned wait=delay?atoi(delay):12;
 // Replay individual request durations from the9December parked-car probe.
 // This is a host model, not another original vehicle observation.
 if(measured){
  if(p[0]==0x22)wait=p[1]==0xf1?108:p[1]==0x59?57:p[2]==5?63:60;
  else wait=p[1]==0x5c?54:p[1]==0x42?57:p[1]==5||p[1]==0x20?60:p[1]==0x40||p[1]==0xd?63:66;
 }
 const char* late=getenv("SUPRA_TEST_FACTORY_RECOVER_DELAY_AT");if(late&&requests==unsigned(atoi(late)))wait=110;
 usleep(wait*1000);
 std::vector<unsigned char> value;
 if(p[0]==0x22){value.push_back(0x62);value.push_back(p[1]);value.push_back(p[2]);
  if(p[1]==0xf1)value.resize(68,0); // Disclosed identity-shaped fixture, not car bytes.
  else if(p[1]==0x59){
   unsigned raw=getenv("SUPRA_TEST_FACTORY_BAD_GEAR")?0xff:measured?0x0c:0x84;
   const char* gearFile=getenv("SUPRA_TEST_GEAR_FILE");
   if(gearFile){FILE* f=fopen(gearFile,"r");bool valid=f&&fscanf(f,"%u",&raw)==1&&raw<=255;if(f)fclose(f);if(!valid)return false;}
   value.push_back(raw);
  }
  else{value.push_back(measured?(p[2]==5?0x31:0x63):0x64);value.push_back(measured?(p[2]==5?0x9a:0x1e):0);}
 }else{value.push_back(0x41);value.push_back(p[1]);
  if(p[1]==0||p[1]==0x20||p[1]==0x40){unsigned char masks[][4]={{0xbe,0x3e,0xa8,0x13},{0xa0,7,0xb0,0x11},{0xfe,0xd0,0x84,0x11}};value.insert(value.end(),masks[p[1]/32],masks[p[1]/32]+4);}
  else if(p[1]==0x42){value.push_back(0x39);value.push_back(0xf8);}
  else if(p[1]==0xd&&getenv("SUPRA_TEST_SPEED_FILE")){
   FILE* f=fopen(getenv("SUPRA_TEST_SPEED_FILE"),"r");unsigned kph=0;bool valid=f&&fscanf(f,"%u",&kph)==1&&kph<=255;if(f)fclose(f);if(!valid)return false;value.push_back(kph);
  }
  else value.push_back(p[1]==5?(measured?0x81:0x88):p[1]==0x5c?(measured?0x88:0x8f):p[1]==0xd?(measured?0:0x50):0x63);
 }
 m.varTag=2;m.src=0x1002;m.dst=0x205e;m.opType=12;
 unsigned char prefix[]={0xf0,0x63,0x71,1,0xf,0xb,0x12,0,(unsigned char)value.size()};m.data.assign(prefix,prefix+9);m.data.insert(m.data.end(),value.begin(),value.end());
 if(getenv("SUPRA_TEST_FACTORY_WRONG_ECU"))m.data[6]=0x13;
 std::vector<unsigned char>b=nbt::most::buildMessage(m);nbt::most::View v;nbt::most::parseView(&b[0],b.size(),v);
 bool consumed=s.consume(v,clockMs());
 // Callback receipt is timely; deliberately deschedule only the caller after it.
 const char* caller=getenv("SUPRA_TEST_FACTORY_CALLER_DELAY_MS");
 if(caller&&((p[0]==0x22&&p[1]==0x42&&p[2]==1)||p[0]==1))usleep(unsigned(atoi(caller))*1000);
 if(observation)*observation=s.observation(clockMs());if(!consumed||s.result!=FactoryDiagnosticState::Complete)return false;out=s.reply;return true;
}
}
