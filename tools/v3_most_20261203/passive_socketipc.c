/* Passive SocketIPC packet recorder. No connections, messages or process hooks.
 * --offline exercises the identical filter/output path without a live interface.
 * Output PCAP preserves original packet timestamps; JSONL adds delivery-time
 * monotonic timestamps. Those are not represented as wire arrival times. */
#include <pcap.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <ctype.h>
#define MAX_BYTES (64UL*1024UL*1024UL)
#define MAX_PACKETS 65536UL
#define MAX_SECONDS 240
static const char *filter_text="host 160.48.199.253 and tcp port 5555";
static volatile sig_atomic_t interrupted;
static void stop(int sig) { (void)sig; interrupted=1; }
static double mono(void) { struct timespec t; if(clock_gettime(CLOCK_MONOTONIC,&t))return -1;return t.tv_sec+t.tv_nsec/1e9; }
static FILE *exclusive(const char *prefix,const char *suffix) {
 char path[4096];int fd;
 if(snprintf(path,sizeof(path),"%s%s",prefix,suffix)>=(int)sizeof(path))return NULL;
 fd=open(path,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return NULL;
 return fdopen(fd,"wb");
}
int main(int argc,char **argv) {
 char err[PCAP_ERRBUF_SIZE];pcap_t *p;pcap_dumper_t *out;struct bpf_program bpf;
 struct pcap_stat stats;FILE *events,*raw;unsigned long count=0,bytes=24,truncated=0,limit_drops=0;
 int offline,rc=0,stats_valid=0;const char *reason="duration";double start,t;
 if(argc!=4 || (strcmp(argv[1],"--offline") && strcmp(argv[1],"--capture"))){fprintf(stderr,"Usage: %s --offline INPUT.pcap OUTPUT_PREFIX | --capture INTERFACE OUTPUT_PREFIX\n",argv[0]);return 2;}
 offline=!strcmp(argv[1],"--offline");
 if(!offline){const char *c; if(strlen(argv[2])>32)return 2;for(c=argv[2];*c;c++)if(!isalnum((unsigned char)*c)&&*c!='_'&&*c!='-')return 2;}
 p=offline?pcap_open_offline(argv[2],err):pcap_open_live(argv[2],65535,0,100,err);
 if(!p){fprintf(stderr,"%s\n",err);return 2;}
 if(pcap_datalink(p)!=DLT_EN10MB || pcap_compile(p,&bpf,filter_text,1,0xffffffff)<0){pcap_close(p);return 2;}
 if(pcap_setfilter(p,&bpf)<0 || (!offline && pcap_setnonblock(p,1,err)<0)){pcap_freecode(&bpf);pcap_close(p);return 2;}
 pcap_freecode(&bpf);
 events=exclusive(argv[3],".events.jsonl");if(!events){pcap_close(p);return 2;}
 raw=exclusive(argv[3],".pcap");if(!raw){fclose(events);pcap_close(p);return 2;}
 out=pcap_dump_fopen(p,raw);if(!out){fclose(raw);fclose(events);pcap_close(p);return 2;}
 start=mono();if(start<0){pcap_dump_close(out);fclose(events);pcap_close(p);return 2;}
 signal(SIGINT,stop);signal(SIGTERM,stop);
 fprintf(events,"{\"kind\":\"capture_start\",\"offline\":%s,\"interface\":\"%s\",\"filter\":\"%s\",\"monotonic_s\":%.9f,\"seconds_limit\":%d,\"byte_limit\":%lu,\"packet_limit\":%lu,\"promiscuous\":false,\"transmitted\":0}\n",offline?"true":"false",offline?"offline-file":argv[2],filter_text,start,MAX_SECONDS,MAX_BYTES,MAX_PACKETS);
 fflush(events);
 while(!interrupted) {
  struct pcap_pkthdr *h;const u_char *data;int n;
  t=mono();if(t<start){reason="clock_error";rc=2;break;}if(t-start>=MAX_SECONDS)break;
  n=pcap_next_ex(p,&h,&data);
  if(n==0){usleep(10000);continue;}
  if(n==-2){reason="eof";break;}
  if(n<0){reason="read_error";rc=2;break;}
  if(h->caplen>65535 || h->caplen>h->len){reason="invalid_packet";rc=2;break;}
  if(bytes+16+h->caplen>MAX_BYTES || count>=MAX_PACKETS){reason="limit";limit_drops++;rc=3;break;}
  pcap_dump((u_char*)out,h,data);count++;bytes+=16+h->caplen;truncated+=h->caplen<h->len;
  fprintf(events,"{\"kind\":\"packet\",\"packet\":%lu,\"monotonic_s\":%.9f,\"pcap_sec\":%ld,\"pcap_usec\":%ld,\"captured\":%u,\"original\":%u}\n",count,mono(),(long)h->ts.tv_sec,(long)h->ts.tv_usec,h->caplen,h->len);
  if(pcap_dump_flush(out) || fflush(events) || ferror(events)){reason="write_error";rc=2;break;}
 }
 if(interrupted){reason="signal";rc=3;}
 memset(&stats,0,sizeof(stats));
 if(!offline){stats_valid=pcap_stats(p,&stats)==0;if(!stats_valid){reason="stats_unavailable";rc=2;}else if(stats.ps_drop||stats.ps_ifdrop){reason="packet_drops";rc=3;}}
 if(pcap_dump_flush(out)){reason="write_error";rc=2;}
 fprintf(events,"{\"kind\":\"capture_summary\",\"packets\":%lu,\"pcap_bytes\":%lu,\"truncated_packets\":%lu,\"budget_dropped_packets\":%lu,\"kernel_stats_valid\":%s,\"kernel_drops\":%u,\"interface_drops\":%u,\"monotonic_s\":%.9f,\"reason\":\"%s\",\"transmitted\":0}\n",count,bytes,truncated,limit_drops,stats_valid?"true":"false",stats.ps_drop,stats.ps_ifdrop,mono(),reason);
 if(fflush(events)||ferror(events)||fsync(fileno(events))||fsync(fileno(raw)))rc=2;
 pcap_dump_close(out);if(fclose(events))rc=2;pcap_close(p);return rc;
}
