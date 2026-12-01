#ifndef SUPRA_FACTORY_TORQUE_RAW_HPP
#define SUPRA_FACTORY_TORQUE_RAW_HPP
#include "most/msg.hpp"
#include "most/ids.hpp"
namespace supra {
// Reference HMI binds ActualValueTorque2 to Vehicle05/00 function0xCD1.
// Keep raw counts separate from physical torque until scale/offset are established.
struct FactoryTorqueRaw {
 unsigned raw; uint64_t at; bool valid;
 FactoryTorqueRaw():raw(0),at(0),valid(false){}
};
inline bool decodeFactoryTorqueRaw(const nbt::most::View& m,unsigned self,uint64_t at,FactoryTorqueRaw& out){
 if(nbt::most::classify(m)!=nbt::most::kNormal||m.src!=0x5000||m.dst!=self||m.fblock!=5||m.inst||m.fkt!=0xcd1)return false;
 out.valid=false;
 if(m.op!=nbt::most::kOpStatus||m.len!=2||!m.data)return true;
 unsigned raw=(unsigned(m.data[0])<<8)|m.data[1];
 if(raw>0xfff)return true;
 out.raw=raw;out.at=at;out.valid=true;return true;
}
}
#endif
