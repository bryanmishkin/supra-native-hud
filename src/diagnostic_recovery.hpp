#ifndef SUPRA_DIAGNOSTIC_RECOVERY_HPP
#define SUPRA_DIAGNOSTIC_RECOVERY_HPP
#include <stdint.h>
namespace supra {
// One recovery clock for the logical tester, not one clock per displayed value.
// These are retry-policy intervals, not a claim about an ECU response lifetime.
class DiagnosticRecovery {
 unsigned failures_;uint64_t until_,since_,lastSuccess_;
public:
 DiagnosticRecovery():failures_(0),until_(0),since_(0),lastSuccess_(0){}
 bool ready(uint64_t at)const{return at>=until_;}
 unsigned failures()const{return failures_;}
 uint64_t until()const{return until_;}
 uint64_t since()const{return since_;}
 uint64_t lastSuccess()const{return lastSuccess_;}
 void failed(uint64_t at){
  if(!failures_)since_=at;
  if(failures_<5)++failures_;
  const unsigned delay=failures_==1?100:250U<<(failures_-2);
  until_=at+delay;
 }
 void accepted(uint64_t at){failures_=0;until_=0;since_=0;lastSuccess_=at;}
};
}
#endif
