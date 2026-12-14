// Actual production Ric parser and I/O state, inert local socket pair.
#define main standalone_entry_for_test
#include "../tools/supra_standalone.cpp"
#undef main
#include <cassert>
struct Peer {
 int fd;std::string kind;unsigned requests;
 Peer(int f,const char* k):fd(f),kind(k),requests(0){}
};
static Bytes exactTest(int fd,unsigned n){Bytes b(n);unsigned at=0;while(at<n){ssize_t x=recv(fd,&b[at],n-at,0);if(x<=0)return Bytes();at+=x;}return b;}
static void writeTest(int fd,const Bytes& b,unsigned begin,unsigned end){while(begin<end){ssize_t n=send(fd,&b[begin],end-begin,0);if(n<=0)return;begin+=n;}}
static void* peerTest(void* v){
 Peer& p=*(Peer*)v;
 for(unsigned i=0;i<2;++i){Bytes h=exactTest(p.fd,16);if(h.empty())break;Bytes body=exactTest(p.fd,read32(h,4)-8);if(body.empty())break;++p.requests;
  unsigned method=(h[2]<<8)|h[3];Bytes reply(h.begin(),h.end());set32(reply,4,method==2?9:8);reply[14]=128;if(method==2)reply.push_back(0);
  if(i==0){
   if(p.kind=="eof"){close(p.fd);return 0;}
   if(p.kind=="bad-sequence")++reply[11];
   if(p.kind=="bad-type")reply[14]=2;
   if(p.kind=="bad-status")reply[15]=1;
   if(p.kind=="bad-presence")reply[16]=2;
   if(p.kind=="bad-length")set32(reply,4,7);
   if(p.kind=="cookie") {Bytes c;const unsigned char cookie[]={255,255,128,0,0,0,0,8,222,173,190,239,1,1,2,0};c.assign(cookie,cookie+16);writeTest(p.fd,c,0,c.size());}
   unsigned split=p.kind=="partial-header"?7:p.kind=="partial-body"?16:0;
   writeTest(p.fd,reply,0,split);usleep(p.kind=="lost"?850000:p.kind=="fast"?1000:550000);writeTest(p.fd,reply,split,reply.size());
  }else writeTest(p.fd,reply,0,reply.size());
 }
 close(p.fd);return 0;
}
int main(){
 signal(SIGPIPE,SIG_IGN);
 const char* cases[]={"fast","header","partial-header","partial-body","cookie","lost","eof","bad-sequence","bad-type","bad-status","bad-presence","bad-length","write","cleanup"};
 for(unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);++i){int sockets[2];assert(!socketpair(AF_UNIX,SOCK_STREAM,0,sockets));fcntl(sockets[0],F_SETFL,O_NONBLOCK);
  Ric r;r.connection.fd=sockets[0];r.log=tmpfile();assert(r.log);Peer peer(sockets[1],cases[i]);pthread_t thread;assert(!pthread_create(&thread,0,peerTest,&peer));
  std::string kind=cases[i];bool recovered=false,failed=false;uint64_t start=now();
  if(kind=="cleanup")r.cleaning=true;
  try{if(kind=="write")r.empty(8,removeBody(0x01000008),500);else assert(!r.check(0x01000008,500));}
  catch(const ReadReplyRecovered& e){assert(e.resource==0x01000008&&!e.present);recovered=true;}
  catch(const std::exception&){failed=true;}
  uint64_t elapsed=now()-start;
  bool expect=kind=="header"||kind=="partial-header"||kind=="partial-body"||kind=="cookie";
  assert(recovered==expect);
  if(expect||kind=="fast"){
   assert(!r.uncertain&&!failed);r.cleaning=true;assert(!r.check(0x01000008,200));
  }else {assert(failed&&r.uncertain);assert(!recovered);}
  if(kind=="lost")assert(elapsed>=740&&elapsed<850);
  if(kind=="write"||kind=="cleanup")assert(elapsed>=490&&elapsed<550);
  shutdown(r.connection.fd,SHUT_RDWR);pthread_join(thread,0);
  assert(peer.requests==(expect||kind=="fast"?2U:1U));
  rewind(r.log);std::string log;char b[2048];while(fgets(b,sizeof(b),r.log))log+=b;
  if(expect)assert(log.find("read_query_resynchronized")!=std::string::npos);
  if(failed)assert(log.find("\"display_io\":\"failure\"")!=std::string::npos);
  printf("{\"case\":\"%s\",\"recovered\":%s,\"uncertain\":%s,\"elapsed_ms\":%llu,\"requests\":%u}\n",cases[i],recovered?"true":"false",r.uncertain?"true":"false",(unsigned long long)elapsed,peer.requests);
 }
}
