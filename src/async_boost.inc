// Included after the existing pressure reader. This thread owns only read-only
// pressure sockets and its separate journal; never the RIC monitor or display.
class AsyncBoost {
 pthread_mutex_t lock_;pthread_t thread_;bool active_,stop_;BoostCandidate latest_;
 std::string local_,gateway_;FILE* log_;
 bool stopping(){pthread_mutex_lock(&lock_);bool s=stop_;pthread_mutex_unlock(&lock_);return s;}
 static void* run(void* ptr){
  AsyncBoost& a=*(AsyncBoost*)ptr;BoostReader reader;Monitor pressureOnly;
  while(!a.stopping()){
   uint64_t started=now();BoostCandidate value;
   try{
    if(ftell(a.log_)>1048576){if(fflush(a.log_)||ftruncate(fileno(a.log_),0))fail("pressure journal rotation");rewind(a.log_);}
    value=reader.sample(a.local_.c_str(),a.gateway_.c_str(),pressureOnly,a.log_);
   }catch(...){value=BoostCandidate();}
   pthread_mutex_lock(&a.lock_);a.latest_=value;pthread_mutex_unlock(&a.lock_);
   while(!a.stopping()&&now()-started<100)usleep(5000);
  }
  return 0;
 }
public:
 AsyncBoost():active_(false),stop_(false),log_(0){pthread_mutex_init(&lock_,0);}
 ~AsyncBoost(){shutdown();pthread_mutex_destroy(&lock_);}
 void start(const char* local,const char* gateway,const char* journal){
  local_=local;gateway_=gateway;std::string path=std::string(journal)+".pressure.jsonl";
  int fd=::open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)fail("new pressure journal required");
  log_=fdopen(fd,"w");if(!log_){close(fd);fail("pressure journal");}
  if(pthread_create(&thread_,0,run,this)){fclose(log_);log_=0;fail("pressure thread");}active_=true;
 }
 BoostCandidate snapshot(){pthread_mutex_lock(&lock_);BoostCandidate value=latest_;pthread_mutex_unlock(&lock_);return value;}
 void shutdown(){
  if(active_){pthread_mutex_lock(&lock_);stop_=true;pthread_mutex_unlock(&lock_);pthread_join(thread_,0);active_=false;}
  if(log_){fclose(log_);log_=0;}
 }
private:AsyncBoost(const AsyncBoost&);AsyncBoost& operator=(const AsyncBoost&);
};
