#include <stdint.h>
#include <string.h>
#include <time.h>
#include <sys/statvfs.h>
#include <sys/wait.h>
#include <assert.h>
#include <errno.h>
#include <unistd.h>
#include <pthread.h>
static pthread_mutex_t barrier=PTHREAD_MUTEX_INITIALIZER;static pthread_cond_t changed=PTHREAD_COND_INITIALIZER;static bool hold=false,inside=false,released=false;
static bool fullDisk=false,partial=false;static unsigned calls=0;
static int spaceProbe(const char* p,struct statvfs* s){int r=::statvfs(p,s);if(!r&&fullDisk)s->f_bavail=0;return r;}
static ssize_t writeProbe(int fd,const void* p,size_t n){pthread_mutex_lock(&barrier);if(hold){hold=false;inside=true;pthread_cond_broadcast(&changed);while(!released)pthread_cond_wait(&changed,&barrier);}pthread_mutex_unlock(&barrier);if(!partial)return ::write(fd,p,n);if(!calls++)return ::write(fd,p,4);errno=ENOSPC;return -1;}
#define statvfs(p,s) spaceProbe(p,s)
#define write writeProbe
#include "trip_journal.hpp"
#undef statvfs
#undef write
using namespace supra;
static off_t size(const std::string& p){struct stat s;assert(!stat(p.c_str(),&s));return s.st_size;}
static void* writer(void*){TripJournal log;log.critical("\"thread_writer\":true",100);assert(!log.failed());return 0;}
int main(){
 char dir[]="/tmp/v22-trip-XXXXXX";assert(mkdtemp(dir));std::string root=dir,base,first;
 for(unsigned trip=0;trip<5;++trip){base=TripJournal::begin(root,1000+trip);assert(!base.empty());if(!trip)first=base;setenv("SUPRA_V22_TRIP_BASE",base.c_str(),1);TripJournal log;
  for(unsigned i=0;i<90;++i)log.event("\"boost_summary\":true,\"trip\":"+boostUnsigned(trip)+",\"tick\":"+boostUnsigned(i),i*10000);assert(!log.failed());}
 assert(recordTail(first+".jsonl",262144).find("\"trip\":0")!=std::string::npos);
 TripJournal log;log.critical("\"early_failure\":true",1);std::string criticalStart=recordTail(base+".critical.jsonl",131072);std::string start=recordTail(base+".start.json",4096);
 for(unsigned i=0;i<1000;++i)log.event("\"data\":"+jsonString(std::string(1000,'x')),i);assert(!log.failed());assert(size(base+".jsonl")<=262144&&size(base+".previous.jsonl")<=262144);assert(recordTail(base+".start.json",4096)==start);
 assert(recordTail(base+".critical.jsonl",131072)==criticalStart); // Detail rotation cannot erase early failures.
 for(unsigned i=0;i<500;++i)log.critical("\"failure_detail\":"+jsonString(std::string(1000,'c')),i);
 assert(!log.failed()&&size(base+".critical.jsonl")<=131072&&size(base+".critical.previous.jsonl")<=131072);
 assert(recordTail(base+".jsonl",262144).find("failure_detail")==std::string::npos);
 {TripJournal fail;fullDisk=true;fail.critical("\"full\":true",1);assert(fail.failed());fullDisk=false;}
 // POSIX record locks alone do not serialize threads in the same process.
 // Hold an actual write open in one thread; a second journal drops, not blocks.
 pthread_mutex_lock(&barrier);hold=true;pthread_t writerThread;assert(!pthread_create(&writerThread,0,writer,0));
 while(!inside)pthread_cond_wait(&changed,&barrier);pthread_mutex_unlock(&barrier);
 {TripJournal contended;contended.event("\"same_process_contended\":true",101);assert(contended.dropped()==1&&!contended.failed());}
 pthread_mutex_lock(&barrier);released=true;pthread_cond_broadcast(&changed);pthread_mutex_unlock(&barrier);assert(!pthread_join(writerThread,0));
 // A real competing process holds the record lock: no blocking, counted loss.
 int ready[2],release[2];assert(!pipe(ready)&&!pipe(release));pid_t pid=fork();assert(pid>=0);
 if(!pid){int fd=open((base+".lock").c_str(),O_WRONLY);struct flock l;memset(&l,0,sizeof(l));l.l_type=F_WRLCK;l.l_whence=SEEK_SET;assert(!fcntl(fd,F_SETLK,&l));assert(::write(ready[1],"R",1)==1);char c;assert(read(release[0],&c,1)==1);close(fd);_exit(0);}
 char c;assert(read(ready[0],&c,1)==1);log.event("\"contended\":true",100);assert(log.dropped()==1&&!log.failed());assert(::write(release[1],"X",1)==1);int status;assert(waitpid(pid,&status,0)==pid&&status==0);log.event("\"after_lock\":true",101);assert(recordTail(base+".jsonl",8192).find("\"dropped_records\":1")!=std::string::npos);
 {TripJournal fail;fullDisk=true;fail.event("\"full\":true",1);assert(fail.failed());fullDisk=false;}
 {TripJournal fail;partial=true;fail.event("\"partial\":true",2);assert(fail.failed());off_t n=size(base+".jsonl");fail.event("\"refused\":true",3);assert(size(base+".jsonl")==n);partial=false;}
 {TripJournal fail;partial=true;calls=0;fail.critical("\"partial\":true",2);assert(fail.failed());off_t n=size(base+".critical.jsonl");fail.critical("\"refused\":true",3);assert(size(base+".critical.jsonl")==n);partial=false;}
 for(unsigned i=0;i<16;++i)assert(!TripJournal::begin(root,2000+i).empty());
 assert(recordTail(first+".start.json",4096).find("\"old_slot_discarded\":true")!=std::string::npos);
 // Malformed allocation state and unowned links never justify evidence deletion.
 {int fd=open((root+"/trips-v22/index").c_str(),O_TRUNC|O_WRONLY);assert(fd>=0&&::write(fd,"bad",3)==3);close(fd);assert(TripJournal::begin(root,3000).empty());fd=open((root+"/trips-v22/index").c_str(),O_TRUNC|O_WRONLY);assert(fd>=0);close(fd);assert(TripJournal::begin(root,3001).empty());}
 assert(!unlink((base+".jsonl").c_str()));assert(!symlink("/dev/null",(base+".jsonl").c_str()));{TripJournal fail;fail.event("\"symlink\":true",3);assert(fail.failed());}
 printf("Trip retention passed: four drives + wake, segment limits, 16-session eviction, real lock contention, reserve, partial write, corrupt index, symlink refusal. Evidence: %s\n",dir);
}
