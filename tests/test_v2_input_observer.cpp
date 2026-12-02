#include "v2_input_observer.hpp"
#include <cassert>
#include <string>
static unsigned requests=0;
namespace nbt {
DsiClient::DsiClient(){}
void DsiClient::putString(std::vector<uint8_t>& p,const char*){p.push_back(0);}
bool DsiClient::setNotification(uint32_t){return true;}
bool DsiClient::sendRequest(uint32_t request,const std::vector<uint8_t>& p){
 assert(request==most::kReqRegisterClient||request==most::kReqRegisterDevCtrls);
 if(request==most::kReqRegisterDevCtrls){assert(p.size()==24);assert(most::rdLe32(&p[4])==8);}
 ++requests;return true;
}
}
static void deliver(supra::V2InputObserver& o,unsigned block,unsigned function){
 nbt::most::Msg m;m.txType=0;m.varTag=2;m.varVal=0;m.src=0x1234;m.dst=0x205e;m.fblock=block;m.inst=3;m.fkt=function;m.opType=12;m.hdrTag=0;m.data.assign(8,0);
 std::vector<unsigned char> b=nbt::most::buildMessage(m);
 supra::V2InputObserver::data(&o.client,0,nbt::most::kInfoMessage,0,&b[0],b.size(),&o);
}
int main(){
 using namespace supra;using namespace nbt::most;FILE* log=tmpfile();assert(log);V2InputObserver o(log);
 V2InputObserver::attached(&o.client,&o);assert(requests==1);
 deliver(o,0xe5,0xc46);assert(!o.records);
 unsigned char response[6]={1,0,0,0,0x5e,0x20};
 V2InputObserver::data(&o.client,0,kInfoClientResponse,0,response,6,&o);assert(o.registered&&o.subscribed&&requests==2);
 unsigned char registry[8]={1,0,0,0,0x34,0x12,3,0xe5};
 V2InputObserver::data(&o.client,0,kAttrRegistry,0,registry,8,&o);
 deliver(o,0xe5,0xc46);deliver(o,0xe5,0xc47);deliver(o,0xe5,0xc4f);assert(o.records==3);
 deliver(o,0xe5,0x999);deliver(o,0x15,0x512);assert(o.records==3);
 V2InputObserver::detached(&o.client,&o);deliver(o,0xe5,0xc46);assert(o.records==3);
 o.finish();deliver(o,0xe5,0xc46);assert(o.records==3&&requests==2);
 rewind(log);std::string text;char buf[1024];while(fgets(buf,sizeof(buf),log))text+=buf;
 assert(text.find("\"registered_source\":true")!=std::string::npos);
 assert(text.find("\"controller_commands\":0")!=std::string::npos);
 assert(text.find("\"input_focus_owned\":false")!=std::string::npos);fclose(log);
}
