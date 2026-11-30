#ifndef SUPRA_OFFLINE_PCAP_QUEUE
#define SUPRA_OFFLINE_PCAP_QUEUE
#if !defined(SUPRA_TEST) || defined(__QNXNTO__)
#error Offline test seam must never be used in a target build
#endif
#include <vector>
#include <sys/time.h>
#include <string.h>
#include <stddef.h>
#define PCAP_ERRBUF_SIZE 256
#define DLT_EN10MB 1
struct bpf_program{};
struct pcap_pkthdr{timeval ts;unsigned caplen,len;};
struct pcap_stat{unsigned ps_recv,ps_drop,ps_ifdrop;};
struct pcap_t{
 std::vector<std::vector<unsigned char> > packets;
 size_t at;bool readFailure,statsFailure;unsigned drops;pcap_pkthdr header;
 pcap_t():at(0),readFailure(false),statsFailure(false),drops(0){memset(&header,0,sizeof(header));}
};
static inline pcap_t* pcap_open_live(const char*,int,int,int,char* e){strcpy(e,"offline seam rejects live opening");return 0;}
static inline void pcap_close(pcap_t* p){delete p;}
static inline int pcap_datalink(pcap_t*){return DLT_EN10MB;}
static inline int pcap_compile(pcap_t*,bpf_program*,const char*,int,unsigned){return -1;}
static inline int pcap_setfilter(pcap_t*,bpf_program*){return -1;}
static inline void pcap_freecode(bpf_program*){}
static inline int pcap_setnonblock(pcap_t*,int,char*){return -1;}
static inline int pcap_next_ex(pcap_t* p,pcap_pkthdr** h,const unsigned char** b){if(p->readFailure)return -1;if(p->at==p->packets.size())return 0;std::vector<unsigned char>& v=p->packets[p->at++];p->header.len=p->header.caplen=v.size();*h=&p->header;*b=&v[0];return 1;}
static inline const char* pcap_geterr(pcap_t*){return "offline seam";}
static inline int pcap_stats(pcap_t* p,pcap_stat* s){memset(s,0,sizeof(*s));s->ps_recv=p->at;s->ps_drop=p->drops;return p->statsFailure?-1:0;}
#endif
