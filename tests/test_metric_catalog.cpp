#include "metric_catalog.hpp"
#include "metric_selection_preference.hpp"
#include <assert.h>
#include <math.h>
#include <limits>
#include <fstream>
#include <iostream>
#include <sys/wait.h>
#include <stdlib.h>

using namespace supra;
static Sample sample(double value,uint64_t at=1000) {
    Sample result;result.value=value;result.at=at;result.valid=true;return result;
}
static void equal(double actual,double expected){assert(fabs(actual-expected)<1e-9);}
static void checkText(MetricId id,MetricUnit unit,double value,const char* text,const char* label) {
    MetricDisplayValue display;
    Sample input=sample(value);
    assert(formatMetric(MetricSlot(id,unit),input,true,1100,300,display)==MetricFresh);
    assert(display.enabled&&display.valid&&!strcmp(display.text,text)&&!strcmp(display.label,label));
    assert(input.at==1000);
}
static void decodeTests() {
    struct Captured {MetricId id;unsigned char bytes[4];size_t size;double expected;};
    // Exact excerpts from the pinned reference-car report. These assertions
    // establish replay/decoding only, not a fresh physical read or poll rate.
    const Captured captures[]={
      {MetricCoolant,{0x41,0x05,0x88,0},3,96},
      {MetricRpm,{0x41,0x0c,0x0a,0x5e},4,663.5},
      {MetricSpeed,{0x41,0x0d,0,0},3,0},
      {MetricBarometric,{0x41,0x33,0x63,0},3,99},
      {MetricVoltage,{0x41,0x42,0x39,0xf8},4,14.840},
      {MetricOil,{0x41,0x5c,0x8f,0},3,103}
    };
    for(unsigned i=0;i<6;++i){
        Sample result;
        assert(decodeSampledMode01(captures[i].id,captures[i].bytes,captures[i].size,1234,result));
        assert(result.valid&&result.at==1234);equal(result.value,captures[i].expected);
        unsigned char corrupted[8]={0};memcpy(corrupted,captures[i].bytes,captures[i].size);
        for(unsigned length=0;length<=7;++length)if(length!=captures[i].size){
            result=sample(123);
            assert(!decodeSampledMode01(captures[i].id,corrupted,length,2345,result));
            assert(!result.valid&&result.at==2345);
        }
        corrupted[0]=0x62;
        assert(!decodeSampledMode01(captures[i].id,corrupted,captures[i].size,0,result));
        corrupted[0]=0x41;corrupted[1]^=0x80;
        assert(!decodeSampledMode01(captures[i].id,corrupted,captures[i].size,0,result));
    }
    Sample result;
    const unsigned char negative[]={0x7f,0x01,0x31};
    assert(!decodeSampledMode01(MetricOil,negative,3,0,result));
    assert(!decodeSampledMode01(MetricOil,0,3,0,result));
    assert(!decodeSampledMode01(MetricBoost,captures[0].bytes,3,0,result));
    for(unsigned raw=0;raw<256;++raw){
        unsigned char bytes[]={0x41,0x5c,static_cast<unsigned char>(raw)};
        assert(decodeSampledMode01(MetricOil,bytes,3,100,result));equal(result.value,static_cast<int>(raw)-40);
        bytes[1]=0x0d;
        assert(decodeSampledMode01(MetricSpeed,bytes,3,100,result)==(raw!=255));
    }
    // Sentinel handling is field-specific: 0xff is a temperature encoding,
    // whereas speed's reference sentinel is rejected. Never zero invalid data.
    const unsigned char hot[]={0x41,0x05,0xff};
    assert(decodeSampledMode01(MetricCoolant,hot,3,100,result));equal(result.value,215);
    const unsigned char noRpm[][4]={{0x41,0x0c,0xff,0xfe},{0x41,0x0c,0xff,0xff}};
    for(unsigned i=0;i<2;++i)assert(!decodeSampledMode01(MetricRpm,noRpm[i],4,100,result));
    const unsigned char volts[]={0x41,0x42,0xff,0xff};
    assert(decodeSampledMode01(MetricVoltage,volts,4,100,result));equal(result.value,65.535);
    std::cout<<"PASS six recorded replies; framing/identifier rejection; 256 temperature and speed encodings; field-specific sentinels\n";
}
static void selectionTests() {
    MetricSelection selected;
    assert(selected.valid());assert(metricDependencies(selected)==31);
    for(unsigned i=0;i<5;++i)selected.slots[i]=MetricSlot(MetricOff);
    assert(metricDependencies(selected)==SourceFactoryRpm);
    for(unsigned i=0;i<5;++i)selected.slots[i]=MetricSlot(MetricOil,MetricFahrenheit);
    assert(!selected.valid()&&selected.valid(true));assert(metricDependencies(selected)==0);
    assert(metricDependencies(selected,true)==(SourceFactoryRpm|SourceOil));
    selected.slots[2]=MetricSlot(MetricBoost,MetricKpa);
    assert(metricDependencies(selected,true)==(SourceFactoryRpm|SourceOil|SourceAbsolutePressure|SourceAmbientPressure));
    selected.slots[1]=MetricSlot(MetricPower);selected.slots[3]=MetricSlot(MetricTorque);
    assert(metricDependencies(selected,true)==(SourceFactoryRpm|SourceOil|SourceAbsolutePressure|SourceAmbientPressure|SourceFactorySport));
    for(unsigned id=0;id<MetricCount;++id){
        MetricId back=MetricOff;const MetricDefinition* definition=metricDefinition(static_cast<MetricId>(id));
        assert(definition&&metricIdFromKey(definition->key,back)&&back==id);
    }
    assert(!metricDefinition(static_cast<MetricId>(999)));
    assert(!metricUnitAllowed(MetricOil,MetricPsi));assert(!metricUnitAllowed(MetricPower,MetricKpa));
    assert(!metricUnitAllowed(MetricOff,MetricFahrenheit));assert(!metricUnitAllowed(MetricGear,static_cast<MetricUnit>(999)));
    std::cout<<"PASS source eligibility; shared dependencies; retained tach/shift RPM; unit validation\n";
}
static void formatTests() {
    checkText(MetricRpm,MetricNative,6500,"6500","RPM");
    checkText(MetricBoost,MetricPsi,14.5,"14.5","B PSI");
    checkText(MetricBoost,MetricKpa,100/6.894757293168,"100","B KPA");
    checkText(MetricBoost,MetricBar,100/6.894757293168,"1.00","B BAR");
    // Independent rounded engineering vectors avoid deriving both sides from
    // the implementation's own conversion constant.
    checkText(MetricBoost,MetricKpa,1,"7","B KPA");
    checkText(MetricBoost,MetricKpa,14.503774,"100","B KPA");
    checkText(MetricBoost,MetricBar,14.503774,"1.00","B BAR");
    checkText(MetricPower,MetricNative,400,"400","HP");
    checkText(MetricTorque,MetricNative,450,"450","TQ");
    checkText(MetricGear,MetricNative,-1,"R","GEAR");
    checkText(MetricGear,MetricNative,0,"N","GEAR");
    checkText(MetricGear,MetricNative,6,"6","GEAR");
    checkText(MetricCoolant,MetricCelsius,96,"96","CLT C");
    checkText(MetricCoolant,MetricFahrenheit,100,"212","CLT F");
    checkText(MetricOil,MetricFahrenheit,103,"217","OIL F");
    checkText(MetricOil,MetricFahrenheit,-40,"-40","OIL F");
    checkText(MetricOil,MetricFahrenheit,0,"32","OIL F");
    checkText(MetricSpeed,MetricMph,160.9344,"100","MPH");
    checkText(MetricSpeed,MetricKph,0,"0","KPH");
    checkText(MetricVoltage,MetricNative,14.840,"14.84","VOLT");
    checkText(MetricBarometric,MetricKpa,99,"99","A KPA");
    checkText(MetricBarometric,MetricBar,99,"0.99","A BAR");
    checkText(MetricBarometric,MetricPsi,99,"14.4","A PSI");
    MetricDisplayValue display;
    const Sample good=sample(103);
    assert(formatMetric(MetricSlot(MetricOil),good,false,1000,300,display)==MetricUnqualified);
    assert(display.enabled&&!display.valid&&!strcmp(display.text,"---"));
    assert(formatMetric(MetricSlot(MetricOil),good,true,1300,300,display)==MetricFresh);
    assert(formatMetric(MetricSlot(MetricOil),good,true,1301,300,display)==MetricStale);
    assert(!display.valid&&!strcmp(display.text,"---"));
    assert(formatMetric(MetricSlot(MetricOil),good,true,999,300,display)==MetricStale);
    assert(formatMetric(MetricSlot(MetricOil),good,true,1000,0,display)==MetricStale);
    assert(formatMetric(MetricSlot(MetricOil),Sample(),true,1000,300,display)==MetricInvalid);
    assert(formatMetric(MetricSlot(MetricGear),sample(1.5),true,1000,300,display)==MetricInvalid);
    assert(formatMetric(MetricSlot(MetricOil),sample(std::numeric_limits<double>::quiet_NaN()),true,1000,300,display)==MetricInvalid);
    assert(formatMetric(MetricSlot(MetricVoltage),sample(std::numeric_limits<double>::infinity()),true,1000,300,display)==MetricInvalid);
    assert(formatMetric(MetricSlot(MetricOil),sample(216),true,1000,300,display)==MetricInvalid);
    assert(formatMetric(MetricSlot(MetricOff),good,false,1000,300,display)==MetricHidden);
    assert(!display.enabled&&!display.valid&&!display.text[0]&&!display.label[0]);
    assert(formatMetric(MetricSlot(MetricOil,MetricPsi),good,true,1000,300,display)==MetricInvalidSelection);
    assert(good.at==1000);
    // Every catalog-supported unit at both canonical limits must fit the
    // narrowest accepted five-character value/label presentation.
    for(unsigned id=1;id<MetricCount;++id)for(unsigned u=0;u<MetricUnitCount;++u){
        const MetricId metric=static_cast<MetricId>(id);const MetricUnit unit=static_cast<MetricUnit>(u);
        if(!metricUnitAllowed(metric,unit))continue;
        const MetricDefinition* definition=metricDefinition(metric);
        const double limits[]={definition->minimum,definition->maximum};
        for(unsigned end=0;end<2;++end){
            assert(formatMetric(MetricSlot(metric,unit),sample(limits[end]),true,1000,300,display)==MetricFresh);
            assert(strlen(display.text)<=5&&strlen(display.label)<=5);
        }
    }
    std::cout<<"PASS physical-unit conversion and display precision; freshness boundaries; unavailable/Off/NaN/invalid states\n";
}
static void rawWrite(const std::string& path,const std::string& bytes) {
    std::ofstream f(path.c_str(),std::ios::binary);f.write(bytes.data(),bytes.size());f.close();assert(f.good());
    assert(!chmod(path.c_str(),0600));
}
static void preferenceTests() {
    MetricSelection defaults,selected;
    const std::string initial=serializeMetricSelection(defaults);
    assert(!initial.empty()&&parseMetricSelection(initial,selected));
    assert(serializeMetricSelection(selected)==initial);
    const std::string bad[]={"",initial.substr(0,initial.size()-1),initial+"\n","supra-metrics-v2\n"+initial.substr(17),std::string(513,'x')};
    for(unsigned i=0;i<sizeof(bad)/sizeof(bad[0]);++i){assert(!parseMetricSelection(bad[i],selected));assert(serializeMetricSelection(selected)==initial);}
    std::string unknown=initial;unknown.replace(unknown.find("engine_rpm"),10,"unknown");
    assert(!parseMetricSelection(unknown,selected));
    std::string nul=initial;nul.insert(nul.find("engine_rpm")+10,1,'\0');
    assert(!parseMetricSelection(nul,selected));
    std::string duplicate=initial;duplicate[duplicate.find("1=")]='0';assert(!parseMetricSelection(duplicate,selected));
    MetricSelection candidate=defaults;candidate.slots[2]=MetricSlot(MetricOil,MetricFahrenheit);
    assert(serializeMetricSelection(candidate).empty());const std::string candidateBytes=serializeMetricSelection(candidate,true);
    assert(!parseMetricSelection(candidateBytes,selected));assert(parseMetricSelection(candidateBytes,selected,true));
    char folder[]="/tmp/supra-metric-test-XXXXXX";assert(mkdtemp(folder));
    const std::string path=std::string(folder)+"/selection";
    assert(writeMetricSelection(path.c_str(),defaults));
    MetricSelection reopened;assert(readMetricSelection(path.c_str(),reopened));assert(serializeMetricSelection(reopened)==initial);
    assert(writeMetricSelection(path.c_str(),candidate,true));assert(!readMetricSelection(path.c_str(),reopened));
    assert(serializeMetricSelection(reopened)==initial);assert(readMetricSelection(path.c_str(),reopened,true));
    assert(serializeMetricSelection(reopened,true)==candidateBytes);
    std::string temporary=path+".new.";char pid[40];snprintf(pid,sizeof(pid),"%ld",static_cast<long>(getpid()));temporary+=pid;
    rawWrite(temporary,"occupied");assert(!writeMetricSelection(path.c_str(),defaults,true));
    assert(readMetricSelection(path.c_str(),reopened,true)&&serializeMetricSelection(reopened,true)==candidateBytes);assert(!unlink(temporary.c_str()));
    const std::string link=std::string(folder)+"/link";assert(!symlink(path.c_str(),link.c_str()));
    assert(!readMetricSelection(link.c_str(),reopened,true));assert(!writeMetricSelection(link.c_str(),defaults,true));assert(!unlink(link.c_str()));
    assert(!::link(path.c_str(),link.c_str()));assert(!readMetricSelection(path.c_str(),reopened,true));assert(!unlink(link.c_str()));
    assert(!chmod(path.c_str(),0666));assert(!readMetricSelection(path.c_str(),reopened,true));assert(!chmod(path.c_str(),0600));
    rawWrite(path,initial.substr(0,35));assert(!readMetricSelection(path.c_str(),reopened,true));
    assert(serializeMetricSelection(reopened,true)==candidateBytes);assert(!writeMetricSelection(path.c_str(),defaults,true));
    assert(!unlink(path.c_str()));assert(writeMetricSelection(path.c_str(),defaults,true));
    // Concurrent replacement must expose only complete old/new generations.
    pid_t child=fork();assert(child>=0);
    if(child==0){
        for(unsigned i=0;i<200;++i)if(!writeMetricSelection(path.c_str(),i%2?defaults:candidate,true))_exit(2);
        _exit(0);
    }
    for(unsigned i=0;i<2000;++i){
        MetricSelection observed;
        if(readMetricSelection(path.c_str(),observed,true)){
            const std::string bytes=serializeMetricSelection(observed,true);
            assert(bytes==initial||bytes==candidateBytes);
        }
    }
    int status=0;assert(waitpid(child,&status,0)==child&&WIFEXITED(status)&&WEXITSTATUS(status)==0);
    assert(!unlink(path.c_str()));assert(!rmdir(folder));
    std::cout<<"PASS versioned five-slot persistence; rejected partial/unknown/unsafe files; failed-save preservation; atomic-generation concurrency\n";
}
int main(){decodeTests();selectionTests();formatTests();preferenceTests();}
