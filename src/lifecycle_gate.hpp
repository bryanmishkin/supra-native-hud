#ifndef SUPRA_LIFECYCLE_GATE_HPP
#define SUPRA_LIFECYCLE_GATE_HPP
#include <stdint.h>
namespace supra {
// Experimental application policy, not a transport decoder or ignition sensor.
// Native HUMode 2 is named Application. Only this mode is opted into here;
// ProfileManager's broader active set (2/3/36/37) is NOT an ignition policy.
// No production caller until service attachment, disconnect delivery and physical
// state transitions are qualified. No timing, file I/O, locks or RPM-path work.
class LifecycleGate {
 uint32_t generation_, sequence_, mode_; bool connected_, valid_;
public:
 LifecycleGate():generation_(0),sequence_(0),mode_(0),connected_(false),valid_(false){}
 bool attach(uint32_t generation){
  if(!generation||generation<=generation_)return false;
  generation_=generation;sequence_=0;connected_=true;valid_=false;return true;
 }
 bool detach(uint32_t generation){
  if(generation!=generation_||!connected_)return false;
  connected_=false;valid_=false;return true;
 }
 bool notification(uint32_t generation,uint32_t sequence,uint32_t attribute,
                   uint32_t result,const unsigned char* payload,unsigned bytes){
  if(!connected_||generation!=generation_||!sequence||sequence<=sequence_)return false;
  if(attribute!=0xc0000000U)return false; // unrelated property is not power
  sequence_=sequence;valid_=false;
  if(result!=0x202||bytes!=4||!payload)return true;
  mode_=uint32_t(payload[0])|(uint32_t(payload[1])<<8)|(uint32_t(payload[2])<<16)|(uint32_t(payload[3])<<24);
  valid_=mode_<=38;return true;
 }
 bool permitsApplication()const{return connected_&&valid_&&mode_==2;}
 uint32_t generation()const{return generation_;}
 uint32_t mode()const{return mode_;}
 bool valid()const{return valid_;}
};
}
#endif
