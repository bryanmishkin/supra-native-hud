#ifndef SUPRA_FACTORY_SPORT_VALUES_HPP
#define SUPRA_FACTORY_SPORT_VALUES_HPP
#include "most/msg.hpp"
#include "most/ids.hpp"
namespace supra {
// Factory normalized sport readouts. Never interpret these percentages as HP/Nm.
struct FactorySportValues {
 unsigned torquePercent,powerPercent; uint64_t at;
 bool torqueValid,powerValid;
 FactorySportValues():torquePercent(0),powerPercent(0),at(0),torqueValid(false),powerValid(false){}
};
// Raw scaling metadata: units and remaining field semantics are not established.
struct FactorySportScaling {
 unsigned codeA,codeB,metadataA,metadataB,metadataC,metadataD;
 uint64_t at; bool valid;
 FactorySportScaling():codeA(0),codeB(0),metadataA(0),metadataB(0),metadataC(0),metadataD(0),at(0),valid(false){}
};
inline bool sportMessage(const nbt::most::View& m,unsigned self,unsigned function){
 return nbt::most::classify(m)==nbt::most::kNormal&&m.src==0x5000&&m.dst==self&&m.fblock==5&&!m.inst&&m.fkt==function;
}
inline bool decodeFactorySportValues(const nbt::most::View& m,unsigned self,uint64_t at,FactorySportValues& out){
 if(!sportMessage(m,self,0xc7b))return false;
 out.torqueValid=out.powerValid=false;
 if(m.op!=nbt::most::kOpStatus||m.len!=2||!m.data)return true;
 out.torquePercent=m.data[0];out.powerPercent=m.data[1];out.at=at;
 out.torqueValid=out.torquePercent<=100;out.powerValid=out.powerPercent<=100;return true;
}
inline bool decodeFactorySportScaling(const nbt::most::View& m,unsigned self,uint64_t at,FactorySportScaling& out){
 if(!sportMessage(m,self,0xc7a))return false;
 out.valid=false;
 if(m.op!=nbt::most::kOpStatus||m.len!=8||!m.data||m.data[0]>15||m.data[1]>15)return true;
 out.codeA=m.data[0];out.codeB=m.data[1];out.metadataA=m.data[2];out.metadataB=m.data[3];
 out.metadataC=(unsigned(m.data[4])<<8)|m.data[5];out.metadataD=(unsigned(m.data[6])<<8)|m.data[7];
 out.at=at;out.valid=true;return true;
}
}
#endif
