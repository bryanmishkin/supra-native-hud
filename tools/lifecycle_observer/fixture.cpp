// Offline replacement for DsiClient. Never compiled into the QNX observer.
#include "dsi_client.hpp"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <assert.h>
namespace nbt {
DsiClient::DsiClient():lib_(0),conn_(0),cli_(0),attached_(false),quiet_(false),quietTx_(false),attachedCb_(0),dataCb_(0),detachedCb_(0),user_(0){}
void DsiClient::setCallbacks(AttachedCb a,DataCb d,void*u){attachedCb_=a;dataCb_=d;user_=u;}
bool DsiClient::setNotification(uint32_t attr){assert(attached_&&attr==0xc0000000U);const char*s=getenv("LIFECYCLE_FIXTURE");if(s&&!strcmp(s,"blocked-subscribe"))for(;;)pause();return true;}
bool DsiClient::open(const char*iface,const char*role,int major,int minor){assert(!strcmp(iface,"DSYSNBTLifecycleInfo")&&!strcmp(role,"PowerStateController")&&major==3&&minor==4);const char*s=getenv("LIFECYCLE_FIXTURE");if(s&&!strcmp(s,"open-fail"))return false;pthread_t t;return !pthread_create(&t,0,threadMain,this);}
void*DsiClient::threadMain(void*v){DsiClient*c=static_cast<DsiClient*>(v);const char*s=getenv("LIFECYCLE_FIXTURE");if(!s)s="normal";if(!strcmp(s,"no-attach"))return 0;c->attached_=true;c->attachedCb_(c,c->user_);unsigned seq=0;
 if(!strcmp(s,"attach-only"))return 0;
 unsigned modes[]={2,2,6,7,8,14,0,2};
 for(unsigned i=0;i<8;++i){unsigned char p[40];memset(p,0,sizeof(p));p[0]=modes[i];c->dataCb_(c,0x202,0xc0000000U,++seq,p,4,c->user_);usleep(50000);if(i==5){c->attached_=false;c->detachedCb_(c,c->user_);usleep(30000);c->attached_=true;c->attachedCb_(c,c->user_);}}
 if(!strcmp(s,"malformed")){unsigned char p[40];memset(p,255,sizeof(p));c->dataCb_(c,0x202,0xc0000000U,++seq,p,4,c->user_);c->dataCb_(c,0x203,0xc0000000U,++seq,p,4,c->user_);c->dataCb_(c,0x202,0xc0000000U,++seq,p,3,c->user_);c->dataCb_(c,0x202,0xc0000001U,++seq,p,40,c->user_);}
 if(!strcmp(s,"flood")){unsigned char p[4]={2,0,0,0};for(unsigned i=0;i<100000;++i)c->dataCb_(c,0x202,0xc0000000U,++seq,p,4,c->user_);}
 if(!strcmp(s,"child-crash"))_exit(9);return 0;
}
}
