// Separate bounded read-only observation; does not draw or modify V2.
#include "dsi_client.hpp"
#include "most/ids.hpp"
#include "gear_program_observation.hpp"
#include <stdio.h>
#include <signal.h>
#include <unistd.h>
#include <time.h>
#include <cstring>
using namespace nbt;
using namespace nbt::most;
static unsigned long long nowMs(){timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (unsigned long long)t.tv_sec*1000+t.tv_nsec/1000000;}
struct Probe {
    uint32_t client;
    uint16_t self;
    bool registered,haveRegistry,controls;
    unsigned attempts,replies,cursor;
    unsigned long long last;
    std::vector<RegistryEntry> targets;
    Probe():client(0),self(0),registered(false),haveRegistry(false),controls(false),attempts(0),replies(0),cursor(0),last(0){}
    void disconnect(){registered=false;haveRegistry=false;controls=false;targets.clear();self=0;client=0;}
    static void attached(DsiClient*c,void*ctx){
        Probe&o=*(Probe*)ctx;o.disconnect();
        std::vector<uint8_t> p;DsiClient::putString(p,"SupraGearProgramReadOnly");
        c->sendRequest(kReqRegisterClient,p);
        for(unsigned i=0;i<kClientSubscriptionCount;++i)c->setNotification(kClientSubscriptions[i]);
    }
    static void detached(DsiClient*,void*ctx){((Probe*)ctx)->disconnect();puts("DETACHED");fflush(stdout);}
    static void data(DsiClient*c,uint32_t,uint32_t id,uint32_t,const uint8_t*p,uint32_t len,void*ctx){
        Probe&o=*(Probe*)ctx;
        if(id==kInfoClientResponse && len>=6){
            o.client=rdLe32(p);o.self=rdLe16(p+4);
            o.registered=o.client!=kClientRefused && o.self!=0;
            o.controls=false;printf("REGISTER %llu client=%u self=%04x accepted=%u\n",nowMs(),o.client,o.self,o.registered);
        }
        if(id==kAttrRegistry){
            std::vector<RegistryEntry> reg;
            o.haveRegistry=decodeRegistry(p,len,reg)&&supra::gearObservationTargets(reg,o.targets);
            if(!o.haveRegistry)o.targets.clear();
            o.controls=false;o.cursor=0;
            printf("REGISTRY %llu accepted=%u targets=%u\n",nowMs(),o.haveRegistry,unsigned(o.targets.size()));
            for(size_t i=0;i<o.targets.size();++i)printf("PROVIDER key=%04x address=%04x\n",o.targets[i].key,o.targets[i].address);
        }
        if(o.registered&&o.haveRegistry&&!o.controls){
            std::vector<uint16_t> keys;
            for(size_t i=0;i<o.targets.size();++i)keys.push_back(o.targets[i].key);
            o.controls=c->sendRequest(kReqRegisterDevCtrls,buildRegisterDevCtrls(o.client,keys));
            printf("CONTROLS sent=%u\n",o.controls);
        }
        if(id==kInfoMessage&&o.registered&&o.haveRegistry&&o.replies<400){
            View m;
            if(parseView(p,len,m)&&m.dst==o.self&&classify(m)==kNormal){
                const RegistryEntry*t=findRegistryEntry(o.targets,registryKey(m.fblock,m.inst));
                if(t&&m.src==t->address&&m.fkt==(m.fblock==0xc0?0xd09:0x228)){
                    supra::GearProgramRaw raw;
                    if(m.fblock==0xc0)supra::decodeGearProgram(m,o.self,t->address,m.inst,raw);
                    printf("RAW %llu src=%04x dst=%04x block=%02x instance=%02x function=%04x op=%u tx=%u varTag=%u varVal=%u bytes=%u format_valid=%u payload=",nowMs(),m.src,m.dst,m.fblock,m.inst,m.fkt,m.op,m.txType,m.varTag,m.varVal,unsigned(m.len),raw.valid);
                    for(size_t i=0;i<m.len&&i<32;++i)printf("%02x",m.data[i]);
                    printf(" truncated=%u",m.len>32);
                    if(raw.valid)for(unsigned i=0;i<9;++i)printf(" field%u=%u",i,raw.field[i]);
                    puts("");++o.replies;
                }
            }
        }
        // DSI sends remain on its callback thread. Silence can reduce the number
        // sent; neither 24 attempts nor a reply is guaranteed by elapsed time.
        if(o.registered&&o.haveRegistry&&o.controls&&o.attempts<24&&nowMs()-o.last>=500){
            const RegistryEntry&t=o.targets[o.cursor++%o.targets.size()];
            Msg m;m.txType=0;m.varTag=1;m.varVal=0;m.src=o.self;m.dst=t.address;
            m.fblock=t.key>>8;m.inst=t.key&255;m.fkt=m.fblock==0xc0?0xd09:0x228;m.opType=kOpGet;m.hdrTag=0;
            std::vector<uint8_t> q;putLe32(q,o.client);std::vector<uint8_t>b=buildMessage(m);q.insert(q.end(),b.begin(),b.end());
            o.last=nowMs();++o.attempts;
            printf("GET %llu key=%04x function=%04x attempt=%u sent=%u\n",o.last,t.key,m.fkt,o.attempts,c->sendRequest(kReqProcessMessage,q));
        }
        fflush(stdout);
    }
};
static void timeout(int){const char msg[]="WATCHDOG_EXIT\n";write(STDOUT_FILENO,msg,sizeof(msg)-1);_exit(124);}
int main(int argc,char**argv){
    if(argc!=2||strcmp(argv[1],"--read-gear-program-raw"))return 64;
    signal(SIGALRM,timeout);alarm(25);setvbuf(stdout,0,_IOLBF,0);
    puts("READ_ONLY_RAW_FORMAT_PROBE: no field is validated as manual gear");
    static Probe p;static DsiClient c;c.setQuiet(true);c.setQuietTx(true);
    c.setCallbacks(Probe::attached,Probe::data,&p);c.setDetachCallback(Probe::detached);
    if(!c.open(kServerInterface,kServerRole,kInterfaceMajor,kInterfaceMinor))return 2;
    sleep(20);puts("PROBE_COMPLETE: request/reply counts are in ordered log; no car mapping claimed");fflush(stdout);_exit(0);
}
