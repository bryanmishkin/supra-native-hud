#ifndef SUPRA_HOST_TEST_PCAP_H
#define SUPRA_HOST_TEST_PCAP_H
#ifndef SUPRA_TEST
#error This fail-closed stub is for loopback tests only
#endif
#ifdef __QNXNTO__
#error Do not use stub on QNX
#endif
#include <sys/time.h>
#include <stddef.h>
#include <string.h>
#define PCAP_ERRBUF_SIZE 256
#define DLT_EN10MB 1
struct pcap_t{};
struct bpf_program{};
struct pcap_pkthdr{timeval ts;unsigned caplen,len;};
struct pcap_stat{unsigned ps_recv,ps_drop,ps_ifdrop;};
static inline pcap_t* pcap_open_live(const char*,int,int,int,char*e){strcpy(e,"host stub: no capture");return 0;}
static inline void pcap_close(pcap_t*){}
static inline int pcap_datalink(pcap_t*){return -1;}
static inline int pcap_compile(pcap_t*,bpf_program*,const char*,int,unsigned){return -1;}
static inline int pcap_setfilter(pcap_t*,bpf_program*){return -1;}
static inline void pcap_freecode(bpf_program*){}
static inline int pcap_setnonblock(pcap_t*,int,char*){return -1;}
static inline int pcap_next_ex(pcap_t*,pcap_pkthdr**,const unsigned char**){return -1;}
static inline const char* pcap_geterr(pcap_t*){return "host stub";}
static inline int pcap_stats(pcap_t*,pcap_stat*){return -1;}
#endif
