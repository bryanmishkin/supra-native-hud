#include "v2_input_observer.hpp"
#include <fcntl.h>
#include <string>
#include <unistd.h>
#include <stdlib.h>
#include <signal.h>
static volatile sig_atomic_t stopped=0;
static void stop(int){stopped=1;}
int main(int argc,char** argv){
 if(argc!=4||std::string(argv[1])!="--observe-only")return 64;
 char* end=0;long seconds=strtol(argv[2],&end,10);if(!end||*end||seconds<1||seconds>30)return 64;
 int fd=open(argv[3],O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return 73;
 FILE* log=fdopen(fd,"w");if(!log){close(fd);return 74;}
 signal(SIGINT,stop);signal(SIGTERM,stop);
 // Process-lifetime storage: asynchronous DSI callbacks cannot outlive it.
 supra::V2InputObserver* observer=new supra::V2InputObserver(log);
 observer->client.setQuiet(true);observer->client.setQuietTx(true);
 observer->client.setCallbacks(supra::V2InputObserver::attached,supra::V2InputObserver::data,observer);
 observer->client.setDetachCallback(supra::V2InputObserver::detached);
 if(!observer->client.open(nbt::most::kServerInterface,nbt::most::kServerRole,nbt::most::kInterfaceMajor,nbt::most::kInterfaceMinor)){observer->finish();return 2;}
 unsigned long long start=supra::V2InputObserver::now();if(!start){observer->finish();return 2;}
 while(!stopped){unsigned long long t=supra::V2InputObserver::now();if(!t||t<start||t-start>=(unsigned long long)seconds*1000)break;usleep(10000);}
 observer->finish();return 0;
}
