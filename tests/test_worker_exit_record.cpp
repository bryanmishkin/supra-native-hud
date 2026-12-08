#include <cassert>
#include <iostream>
#include "worker_exit_record.hpp"
using namespace supra;
int main(){
 const std::string terminal="{\"reason\":\"RPM stale\",\"frames\":674,\"cleanup_verified\":true,\"factory_activity\":false,\"monitor_unknown\":false,\"automatic_resume\":false,\"shared_instance_preserved\":true}\n";
 std::string text;
 for(unsigned i=0;i<60;++i)text+="[DsiClient] native connection setup and symbol resolution output\n";
 text+=terminal;WorkerOutcome o=workerOutcome(text);assert(o.valid&&o.clean);
 assert(text.substr(0,1024).find("RPM stale")==std::string::npos); // recorded old defect
 std::string fields=workerExitFields(o,text,std::string(2000,'x'),2<<8,35);
 assert(fields.find("\"reason\":\"RPM stale\"")!=std::string::npos);
 assert(fields.find("\"cleanup_proven\":true")!=std::string::npos);
 assert(fields.find("\"result_truncated\":true")!=std::string::npos);
 std::cout<<"{"<<fields<<"}\n";
 fields=workerExitFields(o,text,"",SIGTERM,35);assert(fields.find("\"cleanup_proven\":false")!=std::string::npos);std::cout<<"{"<<fields<<"}\n";
 text+="garbage";o=workerOutcome(text);assert(!o.valid);fields=workerExitFields(o,text,"",0,36);assert(fields.find("\"reason\":null")!=std::string::npos);std::cout<<"{"<<fields<<"}\n";
 o.valid=true;o.reason=std::string(255,'\1');
 fields=workerExitFields(o,std::string(4096,'\1'),std::string(4096,'\2'),0,37);
 assert(fields.size()+256<8192);std::cout<<"{"<<fields<<"}\n";
}
