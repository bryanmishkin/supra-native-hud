#ifndef SUPRA_METRIC_CATALOG_HPP
#define SUPRA_METRIC_CATALOG_HPP

#include "hud_core.hpp"
#include "metric_display.hpp"
#include <stdio.h>
#include <string.h>
#include <stddef.h>

namespace supra {
// Offline candidate foundation. No acquisition or production menu is enabled
// by this catalog. The five sampled OBD sources still need live integration
// and target qualification before they may enter a production selection list.
enum MetricId {
    MetricOff, MetricRpm, MetricBoost, MetricPower, MetricTorque, MetricGear,
    MetricCoolant, MetricSpeed, MetricOil, MetricVoltage, MetricBarometric,
    MetricCount
};
enum MetricUnit {
    MetricNative, MetricCelsius, MetricFahrenheit, MetricKpa, MetricPsi,
    MetricBar, MetricKph, MetricMph, MetricUnitCount
};
enum MetricSource {
    SourceFactoryRpm=1, SourceAbsolutePressure=2, SourceAmbientPressure=4,
    SourceFactorySport=8, SourceManualGear=16, SourceCoolant=32,
    SourceRoadSpeed=64, SourceOil=128, SourceVoltage=256, SourceBarometric=512
};
struct MetricDefinition {
    MetricId id;
    const char* key;
    const char* name;
    double minimum, maximum;
    unsigned sources;
    bool releasedSource;
};
inline const MetricDefinition* metricDefinition(MetricId id) {
    static const MetricDefinition definitions[] = {
        {MetricOff,"off","Off",0,0,0,true},
        {MetricRpm,"engine_rpm","Engine RPM",0,7700,SourceFactoryRpm,true},
        {MetricBoost,"boost_pressure","Boost pressure",-30,60,SourceAbsolutePressure|SourceAmbientPressure,true},
        {MetricPower,"factory_power","Factory sport horsepower",0,2000,SourceFactorySport,true},
        {MetricTorque,"factory_torque","Factory sport torque",0,2000,SourceFactorySport,true},
        {MetricGear,"manual_gear","Selected manual gear",-1,6,SourceManualGear,true},
        {MetricCoolant,"coolant_temperature","Engine coolant temperature",-40,215,SourceCoolant,false},
        {MetricSpeed,"road_speed","Road speed",0,254,SourceRoadSpeed,false},
        {MetricOil,"oil_temperature","Engine oil temperature",-40,215,SourceOil,false},
        {MetricVoltage,"control_voltage","Control-module supply voltage",0,65.535,SourceVoltage,false},
        {MetricBarometric,"barometric_pressure","Barometric pressure",0,255,SourceBarometric,false}
    };
    return id>=MetricOff&&id<MetricCount ? &definitions[static_cast<unsigned>(id)] : 0;
}
inline const char* metricUnitKey(MetricUnit unit) {
    static const char* names[]={"native","celsius","fahrenheit","kpa","psi","bar","kph","mph"};
    return unit>=MetricNative&&unit<MetricUnitCount ? names[static_cast<unsigned>(unit)] : 0;
}
inline bool metricIdFromKey(const char* key,MetricId& result) {
    if(!key)return false;
    for(unsigned i=0;i<MetricCount;++i)if(!strcmp(key,metricDefinition(static_cast<MetricId>(i))->key)){
        result=static_cast<MetricId>(i);return true;
    }
    return false;
}
inline bool metricUnitFromKey(const char* key,MetricUnit& result) {
    if(!key)return false;
    for(unsigned i=0;i<MetricUnitCount;++i)if(!strcmp(key,metricUnitKey(static_cast<MetricUnit>(i)))){
        result=static_cast<MetricUnit>(i);return true;
    }
    return false;
}
inline bool metricUnitAllowed(MetricId id,MetricUnit unit) {
    if(!metricDefinition(id)||!metricUnitKey(unit))return false;
    if(unit==MetricNative)return true;
    if(id==MetricCoolant||id==MetricOil)return unit==MetricCelsius||unit==MetricFahrenheit;
    if(id==MetricBoost||id==MetricBarometric)return unit==MetricKpa||unit==MetricPsi||unit==MetricBar;
    if(id==MetricSpeed)return unit==MetricKph||unit==MetricMph;
    return false;
}
struct MetricSlot {
    MetricId metric; MetricUnit unit;
    MetricSlot(MetricId id=MetricOff,MetricUnit u=MetricNative):metric(id),unit(u){}
};
struct MetricSelection {
    MetricSlot slots[5];
    MetricSelection() {
        const MetricId ids[]={MetricRpm,MetricBoost,MetricPower,MetricTorque,MetricGear};
        for(unsigned i=0;i<5;++i)slots[i]=MetricSlot(ids[i]);
    }
    bool valid(bool allowSampledCandidates=false)const {
        for(unsigned i=0;i<5;++i){
            const MetricDefinition* def=metricDefinition(slots[i].metric);
            if(!def||!metricUnitAllowed(slots[i].metric,slots[i].unit)||
               (!allowSampledCandidates&&!def->releasedSource))return false;
        }
        return true;
    }
};
// A dependency plan, not a polling scheduler. Acquisition continues to belong
// to the existing owner. RPM remains necessary for tach/shift when hidden.
inline unsigned metricDependencies(const MetricSelection& selected,bool allowSampledCandidates=false) {
    if(!selected.valid(allowSampledCandidates))return 0;
    unsigned mask=SourceFactoryRpm;
    for(unsigned i=0;i<5;++i)mask|=metricDefinition(selected.slots[i].metric)->sources;
    return mask;
}
enum MetricDisplayStatus {
    MetricHidden, MetricFresh, MetricUnqualified, MetricInvalid,
    MetricStale, MetricInvalidSelection
};
inline MetricUnit metricResolvedUnit(MetricId id,MetricUnit unit) {
    if(unit!=MetricNative)return unit;
    if(id==MetricCoolant||id==MetricOil)return MetricCelsius;
    if(id==MetricSpeed)return MetricKph;
    if(id==MetricBoost)return MetricPsi;
    if(id==MetricBarometric)return MetricKpa;
    return MetricNative;
}
inline MetricDisplayStatus formatMetric(const MetricSlot& slot,const Sample& sample,
        bool targetQualified,uint64_t nowMs,uint64_t maxAgeMs,MetricDisplayValue& display) {
    display=MetricDisplayValue();
    const MetricDefinition* def=metricDefinition(slot.metric);
    if(!def||!metricUnitAllowed(slot.metric,slot.unit))return MetricInvalidSelection;
    if(slot.metric==MetricOff)return MetricHidden;
    display.enabled=true;
    strcpy(display.text,"---");
    const MetricUnit unit=metricResolvedUnit(slot.metric,slot.unit);
    const char* label="";
    switch(slot.metric){
      case MetricRpm:label="RPM";break;
      case MetricBoost:label=unit==MetricPsi?"B PSI":unit==MetricBar?"B BAR":"B KPA";break;
      case MetricPower:label="HP";break;
      case MetricTorque:label="TQ";break;
      case MetricGear:label="GEAR";break;
      case MetricCoolant:label=unit==MetricFahrenheit?"CLT F":"CLT C";break;
      case MetricSpeed:label=unit==MetricMph?"MPH":"KPH";break;
      case MetricOil:label=unit==MetricFahrenheit?"OIL F":"OIL C";break;
      case MetricVoltage:label="VOLT";break;
      case MetricBarometric:label=unit==MetricPsi?"A PSI":unit==MetricBar?"A BAR":"A KPA";break;
      default:return MetricInvalidSelection;
    }
    strcpy(display.label,label);
    if(!targetQualified)return MetricUnqualified;
    // Comparisons also reject NaN and infinities. Never refresh sample.at here.
    if(!sample.valid||!(sample.value>=def->minimum&&sample.value<=def->maximum)||
       (slot.metric==MetricGear&&sample.value!=static_cast<int>(sample.value)))return MetricInvalid;
    if(!maxAgeMs||nowMs<sample.at||nowMs-sample.at>maxAgeMs)return MetricStale;
    double value=sample.value;
    if(slot.metric==MetricGear){
        display.text[0]=value==-1?'R':value==0?'N':static_cast<char>('0'+static_cast<int>(value));
        display.text[1]=0;
    }else{
        unsigned decimals=0;
        if(slot.metric==MetricCoolant||slot.metric==MetricOil){
            if(unit==MetricFahrenheit)value=value*1.8+32;
        }else if(slot.metric==MetricSpeed){
            if(unit==MetricMph)value/=1.609344;
        }else if(slot.metric==MetricBoost){
            if(unit==MetricKpa)value*=6.894757293168;
            else if(unit==MetricBar)value*=0.06894757293168;
            // Whole kPa keeps even the bounded negative range readable in the
            // narrow center positions. Canonical precision remains unchanged.
            decimals=unit==MetricBar?2:unit==MetricKpa?0:1;
        }else if(slot.metric==MetricBarometric){
            if(unit==MetricPsi)value/=6.894757293168;
            else if(unit==MetricBar)value/=100;
            decimals=unit==MetricBar?2:unit==MetricPsi?1:0;
        }else if(slot.metric==MetricVoltage)decimals=2;
        int n=snprintf(display.text,sizeof(display.text),"%.*f",static_cast<int>(decimals),value);
        if(n<0||static_cast<size_t>(n)>=sizeof(display.text)){strcpy(display.text,"---");return MetricInvalid;}
    }
    display.valid=true;return MetricFresh;
}

// Single-response Mode01 decoder for the six captured PIDs only. Input is the
// complete decoded service payload, after ECU/transport correlation. No request,
// connection, session change, or DID sweep is performed by this function.
// Reference sentinel exclusions are conservative pending target qualification.
inline bool decodeSampledMode01(MetricId expected,const unsigned char* bytes,size_t size,
        uint64_t receivedAt,Sample& result) {
    result=Sample();result.at=receivedAt;
    unsigned pid=0;size_t wanted=3;
    switch(expected){
      case MetricCoolant:pid=0x05;break;
      case MetricRpm:pid=0x0c;wanted=4;break;
      case MetricSpeed:pid=0x0d;break;
      case MetricBarometric:pid=0x33;break;
      case MetricVoltage:pid=0x42;wanted=4;break;
      case MetricOil:pid=0x5c;break;
      default:return false;
    }
    if(!bytes||size!=wanted||bytes[0]!=0x41||bytes[1]!=pid)return false;
    unsigned raw=bytes[2];if(wanted==4)raw=raw*256+bytes[3];
    if((expected==MetricRpm&&raw>=0xfffe)||(expected==MetricSpeed&&raw==255))return false;
    double value=raw;
    if(expected==MetricCoolant||expected==MetricOil)value-=40;
    else if(expected==MetricRpm)value/=4;
    else if(expected==MetricVoltage)value/=1000;
    result.value=value;result.valid=true;return true;
}
}
#endif
