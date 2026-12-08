// One sequential reader owns this socket. No receiver/display calls use it.
// After any failed transaction discard the stream before another request.
class DiagnosticSession {
 Fd socket_;unsigned generation_;
public:
 DiagnosticSession():generation_(0){}
 void reset(){if(socket_.fd>=0){close(socket_.fd);socket_.fd=-1;}}
 int acquire(const char* local,const char* gateway,uint64_t deadline,PressureTrace& trace){
  if(socket_.fd>=0){
   // An EOF or unsolicited/late byte must not become the next request's reply.
   unsigned char byte;ssize_t n=recv(socket_.fd,&byte,1,MSG_PEEK);
   if(n>=0||(errno!=EAGAIN&&errno!=EWOULDBLOCK))reset();
  }
  trace.connectionReused=socket_.fd>=0;
  if(socket_.fd<0){
   connectTo(socket_,gateway,6801,local,deadline);
   int one=1;
   if(fcntl(socket_.fd,F_SETFD,FD_CLOEXEC)||setsockopt(socket_.fd,IPPROTO_TCP,TCP_NODELAY,&one,sizeof(one)))fail("diagnostic socket options");
   ++generation_;
  }
  trace.connectionGeneration=generation_;return socket_.fd;
 }
private:DiagnosticSession(const DiagnosticSession&);DiagnosticSession& operator=(const DiagnosticSession&);
};

static const char* diagnosticGatewayError(unsigned kind){
 switch(kind){
 case 0x40:return "gateway_incorrect_tester_address";
 case 0x41:return "gateway_incorrect_control_word";
 case 0x42:return "gateway_incorrect_format";
 case 0x43:return "gateway_incorrect_destination";
 case 0x44:return "gateway_message_too_large";
 case 0x45:return "gateway_diagnostic_not_ready";
 case 0xff:return "gateway_negative_acknowledgment";
 default:return 0;
 }
}
// Keep a bounded recovery attempt after short interruptions; prolonged failure
// still falls back to the previous one-second ceiling, never a busy retry loop.

#ifdef SUPRA_V22
static unsigned diagnosticRetryDelay(unsigned failures){
 return failures<3?0:failures==3?250:failures==4?500:1000;
}

#endif
