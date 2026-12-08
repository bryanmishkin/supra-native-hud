/* Link-only host fixture for the existing SUPRA_TEST test-only interface.
 * Every packet-capture call aborts: this fixture cannot capture or authorize
 * factory traffic. Public libpcap headers remain the compile-time contract.
 */
#include <pcap.h>
#include <stdlib.h>
pcap_t *pcap_open_live(const char *n,int s,int p,int m,char *e) {
    (void)n;(void)s;(void)p;(void)m;(void)e;abort();
}
int pcap_datalink(pcap_t *p) {(void)p;abort();}
int pcap_compile(pcap_t *p,struct bpf_program *f,const char *s,int o,bpf_u_int32 m) {
    (void)p;(void)f;(void)s;(void)o;(void)m;abort();
}
int pcap_setfilter(pcap_t *p,struct bpf_program *f) {(void)p;(void)f;abort();}
void pcap_freecode(struct bpf_program *f) {(void)f;abort();}
int pcap_setnonblock(pcap_t *p,int b,char *e) {(void)p;(void)b;(void)e;abort();}
int pcap_next_ex(pcap_t *p,struct pcap_pkthdr **h,const u_char **d) {(void)p;(void)h;(void)d;abort();}
int pcap_stats(pcap_t *p,struct pcap_stat *s) {(void)p;(void)s;abort();}
void pcap_close(pcap_t *p) {(void)p;abort();}
char *pcap_geterr(pcap_t *p) {(void)p;abort();}
int pcap_fileno(pcap_t *p) {(void)p;abort();}
