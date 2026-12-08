#ifndef SUPRA_WORKER_EXIT_RECORD_HPP
#define SUPRA_WORKER_EXIT_RECORD_HPP
#include "worker_outcome.hpp"
#include "boost_diagnostics.hpp"
#include <sys/wait.h>
namespace supra {
inline std::string exitJsonTail(const std::string& text,size_t rawLimit,size_t encodedLimit,bool& truncated){
 size_t start=text.size()>rawLimit?text.size()-rawLimit:0;
 std::string encoded=jsonString(text.substr(start));
 // Bound the escaped representation too: control bytes can expand sixfold.
 while(encoded.size()>encodedLimit&&start<text.size()){
  ++start;encoded=jsonString(text.substr(start));
 }
 truncated=start!=0;return encoded;
}
inline std::string workerExitFields(const WorkerOutcome& o,const std::string& text,
                                   const std::string& errors,int status,unsigned starts){
 const bool exited=WIFEXITED(status);
 const bool cleanup=exited&&(WEXITSTATUS(status)==0||WEXITSTATUS(status)==2)&&o.valid&&o.clean;
 bool resultTruncated=false,stderrTruncated=false;
 const std::string resultTail=exitJsonTail(text,2048,4096,resultTruncated);
 const std::string stderrTail=exitJsonTail(errors,1024,1024,stderrTruncated);
 return "\"worker_exit\":true,\"starts\":"+boostUnsigned(starts)+
  ",\"wait_status\":"+boostSigned(status)+",\"result_valid\":"+(o.valid?"true":"false")+
  ",\"reason\":"+(o.valid?jsonString(o.reason):"null")+
  ",\"frames\":"+boostUnsigned(o.frames)+",\"cleanup_proven\":"+(cleanup?"true":"false")+
  ",\"factory_activity\":"+(o.foreign?"true":"false")+",\"monitor_unknown\":"+(o.unknown?"true":"false")+
  ",\"exit_code\":"+(exited?boostSigned(WEXITSTATUS(status)):"null")+
  ",\"term_signal\":"+(WIFSIGNALED(status)?boostSigned(WTERMSIG(status)):"null")+
  ",\"result_bytes\":"+boostUnsigned(text.size())+",\"result_truncated\":"+(resultTruncated?"true":"false")+
  ",\"result_tail\":"+resultTail+",\"stderr_truncated\":"+(stderrTruncated?"true":"false")+
  ",\"stderr_tail\":"+stderrTail;
}
}
#endif
