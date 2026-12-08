#ifndef SUPRA_BOUNDED_RAM_JOURNAL_HPP
#define SUPRA_BOUNDED_RAM_JOURNAL_HPP
#include <stdio.h>
#include <stdint.h>
#include <unistd.h>
namespace supra {
// Single-owner stdio journal. No fsync on the draw path. Ordinary records are
// flushed once per100ms service interval; shutdown/errors may force a flush.
// This bounds buffering, not filesystem call latency or crash durability.
class BoundedRamJournal {
 uint64_t last_; bool reported_;
public:
 BoundedRamJournal():last_(0),reported_(false){}
 void service(FILE*& file,uint64_t t,bool force=false) {
  if(!file)return;
  bool bad=ferror(file)!=0;long size=ftell(file);bad=bad||size<0;
  if(!bad&&(force||t<last_||t-last_>=100||size>1048576)){
   bad=fflush(file)!=0;last_=t;
   if(!bad&&size>1048576){bad=ftruncate(fileno(file),0)!=0;if(!bad)rewind(file);}
  }
  if(bad){
   if(!reported_){reported_=true;fputs("RAM journal unavailable; operation continues; diagnostic coverage incomplete\n",stderr);}
   fclose(file);file=0;
  }
 }
};
}
#endif
