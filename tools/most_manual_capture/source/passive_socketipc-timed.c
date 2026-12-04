/* Separate passive recorder. --offline never opens a live interface.
 * A pipe readiness record is emitted only after capture/filter/output setup.
 * A main-entry alarm bounds user-space initialization, capture and shutdown;
 * loader time and an uninterruptible kernel operation are NOT bounded here.
 * No process, service, routing or firmware changes. */
#include <pcap.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>
#include <errno.h>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <limits.h>
#define PACKETS 65536UL
#define SUMMARY_RESERVE 2048UL
static const char *filter_text="host 160.48.199.253 and tcp port 5555";
static volatile sig_atomic_t interrupted;
static void stop(int sig) { (void)sig; interrupted=1; }
/* SIGALRM intentionally keeps its default terminating disposition. Missing
 * final summary is a capture failure, never a successful complete recording. */
static double mono(void) { struct timespec t; if(clock_gettime(CLOCK_MONOTONIC,&t))return -1;return t.tv_sec+t.tv_nsec/1e9; }
static FILE *exclusive(const char *prefix,const char *suffix) {
 char path[4096];int fd;FILE *f;
 if(snprintf(path,sizeof(path),"%s%s",prefix,suffix)>=(int)sizeof(path)){errno=ENAMETOOLONG;return NULL;}
 fd=open(path,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return NULL;
 if(fcntl(fd,F_SETFD,FD_CLOEXEC)<0){close(fd);return NULL;}
 f=fdopen(fd,"wb");if(!f){close(fd);return NULL;}setvbuf(f,NULL,_IONBF,0);return f;
}
static int room(FILE *f,unsigned long reserve,unsigned long next) {
 struct statvfs s;uint64_t available;
 if(fstatvfs(fileno(f),&s))return -1;
 available=(uint64_t)s.f_bavail*(uint64_t)s.f_frsize;
 return available >= (uint64_t)reserve+next;
}
static unsigned long number(const char *s) {
 char *end;unsigned long n;errno=0;n=strtoul(s,&end,10);
 if(errno||!s[0]||*end||s[0]=='-'||n>1024UL*1024UL*1024UL)return ULONG_MAX;
 return n;
}
int main(int argc,char **argv) {
 char err[PCAP_ERRBUF_SIZE],line[1536];pcap_t *p=NULL;pcap_dumper_t *out=NULL;struct bpf_program bpf;
 struct pcap_stat stats;struct stat fdstat;FILE *events=NULL,*raw=NULL,*claim=NULL;
 unsigned long count=0,bytes=24,event_bytes=0,truncated=0,limit_drops=0;
 unsigned long budget=4UL*1024*1024,reserve=8UL*1024*1024,seconds=240,packet_limit=PACKETS;
 int offline,rc=2,stats_valid=0,ready_fd=-1,i,n;const char *reason="initialization_error",*nonce=NULL;
 double start=mono(),capture_start=0,t;int capture_ready=0;
 signal(SIGALRM,SIG_DFL);alarm(240);signal(SIGINT,stop);signal(SIGTERM,stop);signal(SIGPIPE,SIG_IGN);
 if(argc<4 || (strcmp(argv[1],"--offline") && strcmp(argv[1],"--capture")))goto usage;
 offline=!strcmp(argv[1],"--offline");
 for(i=4;i<argc;i+=2){
  unsigned long v;if(i+1>=argc)goto usage;
  if(!strcmp(argv[i],"--nonce")){nonce=argv[i+1];continue;}
  v=number(argv[i+1]);if(v==ULONG_MAX)goto usage;
  if(!strcmp(argv[i],"--max-bytes"))budget=v;
  else if(!strcmp(argv[i],"--reserve-bytes"))reserve=v;
  else if(!strcmp(argv[i],"--seconds"))seconds=v;
  else if(!strcmp(argv[i],"--max-packets"))packet_limit=v;
  else if(!strcmp(argv[i],"--ready-fd")&&v>=3&&v<=1024)ready_fd=(int)v;
  else goto usage;
 }
 if(budget<4096||seconds<2||seconds>240||packet_limit<1||packet_limit>PACKETS||start<0)goto usage;
 if(!offline&&strcmp(argv[2],"veom0")){fprintf(stderr,"Live recorder accepts only veom0\n");return 2;}
 if(ready_fd>=0){
  if(!nonce||strlen(nonce)!=32||strspn(nonce,"0123456789abcdef")!=32||fstat(ready_fd,&fdstat)||!S_ISFIFO(fdstat.st_mode))goto usage;
  if(fcntl(ready_fd,F_SETFD,FD_CLOEXEC)<0||fcntl(ready_fd,F_SETFL,O_NONBLOCK)<0)goto done;
 }else if(nonce)goto usage;
 /* Arm the requested deadline before claiming output. Round positive remaining
  * seconds up: truncation can erase the intended shutdown margin. The absolute
  * alarm deadline can exceed the requested main-entry budget by less than 1s. */
 t=mono();if(t<start||t-start>=seconds-1){reason="initialization_deadline";goto done;}
 {
  double remaining=seconds-(t-start);
  unsigned int alarm_seconds=(unsigned int)remaining;
  if((double)alarm_seconds<remaining)++alarm_seconds;
  alarm(alarm_seconds);
 }
 /* One prefix is one experiment. Claim persists after any outcome, including
  * failure/crash. Never remove a stale claim or kill a process by stored PID. */
 claim=exclusive(argv[3],".claim");if(!claim){perror("claim (existing experiment refused)");goto done;}
 if(fclose(claim)){claim=NULL;goto done;}claim=NULL;
 t=mono();if(t<start||t-start>=seconds-1){reason="initialization_deadline";goto done;}
 events=exclusive(argv[3],".events.jsonl");if(!events)goto done;
 if(room(events,reserve,SUMMARY_RESERVE+24)<=0){reason="storage_reserve";goto summary;}
 raw=exclusive(argv[3],".pcap");if(!raw)goto summary;
 p=offline?pcap_open_offline(argv[2],err):pcap_open_live(argv[2],65535,0,100,err);
 if(!p){fprintf(stderr,"capture initialization: %s\n",err);goto summary;}
 if(pcap_datalink(p)!=DLT_EN10MB||pcap_compile(p,&bpf,filter_text,1,0xffffffff)<0)goto summary;
 n=pcap_setfilter(p,&bpf);pcap_freecode(&bpf);if(n<0||(!offline&&pcap_setnonblock(p,1,err)<0))goto summary;
 out=pcap_dump_fopen(p,raw);if(!out)goto summary;
 if(pcap_dump_flush(out))goto summary;
 capture_start=mono();if(capture_start<start||capture_start-start>=seconds-1||interrupted){reason="initialization_deadline";goto summary;}
 n=snprintf(line,sizeof(line),"{\"kind\":\"capture_start\",\"offline\":%s,\"interface\":\"%s\",\"filter\":\"%s\",\"monotonic_s\":%.9f,\"main_entry_s\":%.9f,\"seconds_limit\":%lu,\"combined_byte_limit\":%lu,\"free_space_reserve\":%lu,\"packet_limit\":%lu,\"promiscuous\":false,\"transmitted\":0}\n",offline?"true":"false",offline?"offline-file":"veom0",filter_text,capture_start,start,seconds,budget,reserve,packet_limit);
 if(n<0||n>=(int)sizeof(line)||(unsigned long)n+bytes+SUMMARY_RESERVE>budget||fwrite(line,1,n,events)!=(size_t)n){reason="write_error";goto summary;}event_bytes+=n;
 if(fsync(fileno(events))||fsync(fileno(raw))){reason="write_error";goto summary;}
 if(ready_fd>=0){
  n=snprintf(line,sizeof(line),"READY %s %ld %.9f\n",nonce,(long)getpid(),mono());
  if(write(ready_fd,line,n)!=n){reason="readiness_error";goto summary;}
  close(ready_fd);ready_fd=-1;
 }
 capture_ready=1;rc=0;reason="duration";
 while(!interrupted){
  struct pcap_pkthdr *h;const u_char *data;unsigned long next;
  t=mono();if(t<start){reason="clock_error";rc=2;break;}
  if(t-start>=seconds-1)break; /* reserved shutdown second; alarm remains armed */
  n=pcap_next_ex(p,&h,&data);
  if(n==0){usleep(10000);continue;}if(n==-2){reason="eof";break;}
  if(n<0){reason="read_error";rc=2;break;}
  if(h->caplen>65535||h->caplen>h->len){reason="invalid_packet";rc=2;break;}
  n=snprintf(line,sizeof(line),"{\"kind\":\"packet\",\"packet\":%lu,\"monotonic_s\":%.9f,\"pcap_sec\":%ld,\"pcap_usec\":%ld,\"captured\":%u,\"original\":%u}\n",count+1,mono(),(long)h->ts.tv_sec,(long)h->ts.tv_usec,h->caplen,h->len);
  if(n<0||n>=(int)sizeof(line)){reason="write_error";rc=2;break;}
  next=16+h->caplen+(unsigned long)n;
  if(bytes+event_bytes+next+SUMMARY_RESERVE>budget||count>=packet_limit){reason="limit";limit_drops++;rc=3;break;}
  if(room(events,reserve,next+SUMMARY_RESERVE)<=0){reason="storage_reserve";limit_drops++;rc=3;break;}
  pcap_dump((u_char*)out,h,data);
  if(pcap_dump_flush(out)){reason="write_error";rc=2;break;}
  bytes+=16+h->caplen;count++;truncated+=h->caplen<h->len;
  if(fwrite(line,1,n,events)!=(size_t)n){reason="write_error";rc=2;break;}event_bytes+=n;
 }
 if(interrupted){reason="signal";rc=3;}
summary:
 memset(&stats,0,sizeof(stats));
 if(capture_ready&&!offline){stats_valid=pcap_stats(p,&stats)==0;if(!stats_valid){reason="stats_unavailable";rc=2;}else if(stats.ps_drop||stats.ps_ifdrop){reason="packet_drops";rc=3;}}
 if(out&&pcap_dump_flush(out)){reason="write_error";rc=2;}
 if(events){
  long actual_raw=raw?ftell(raw):0,actual_events=ftell(events);
  n=snprintf(line,sizeof(line),"{\"kind\":\"capture_summary\",\"packets\":%lu,\"pcap_bytes\":%lu,\"truncated_packets\":%lu,\"budget_dropped_packets\":%lu,\"kernel_stats_valid\":%s,\"kernel_drops\":%u,\"interface_drops\":%u,\"monotonic_s\":%.9f,\"reason\":\"%s\",\"capture_ready\":%s,\"main_elapsed_s\":%.9f,\"combined_byte_limit\":%lu,\"actual_bytes_before_summary\":%ld,\"transmitted\":0}\n",count,bytes,truncated,limit_drops,stats_valid?"true":"false",stats.ps_drop,stats.ps_ifdrop,mono(),reason,capture_ready?"true":"false",mono()-start,budget,actual_raw+actual_events);
  if(n<0||n>=(int)sizeof(line)||actual_raw<0||actual_events<0||(unsigned long)(actual_raw+actual_events+n)>budget||fwrite(line,1,n,events)!=(size_t)n||fsync(fileno(events)))rc=2;
 }
done:
 if(out){if(fsync(fileno(raw)))rc=2;pcap_dump_close(out);raw=NULL;}
 if(raw&&fclose(raw))rc=2;if(events&&fclose(events))rc=2;if(p)pcap_close(p);
 if(ready_fd>=0)close(ready_fd);
 fprintf(stderr,"recorder reason=%s ready=%d exit=%d (missing/partial summary means incomplete evidence)\n",reason,capture_ready,rc);
 alarm(0);return rc;
usage:
 fprintf(stderr,"Usage: %s --offline INPUT.pcap PREFIX | --capture veom0 PREFIX [--max-bytes N] [--reserve-bytes N] [--seconds 2..240] [--max-packets N] [--ready-fd FD --nonce 32hex]\n",argv[0]);return 2;
}
