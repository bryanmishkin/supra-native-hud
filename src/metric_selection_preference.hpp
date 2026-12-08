#ifndef SUPRA_METRIC_SELECTION_PREFERENCE_HPP
#define SUPRA_METRIC_SELECTION_PREFERENCE_HPP
#include "metric_catalog.hpp"
#include <string>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>

namespace supra {
inline std::string serializeMetricSelection(const MetricSelection& selection,bool allowSampledCandidates=false) {
    if(!selection.valid(allowSampledCandidates))return std::string();
    std::string encoded="supra-metrics-v1\n";
    for(unsigned i=0;i<5;++i){
        encoded+=static_cast<char>('0'+i);encoded+='=';
        encoded+=metricDefinition(selection.slots[i].metric)->key;encoded+=':';
        encoded+=metricUnitKey(selection.slots[i].unit);encoded+='\n';
    }
    return encoded;
}
inline bool parseMetricSelection(const std::string& encoded,MetricSelection& lastGood,bool allowSampledCandidates=false) {
    const std::string header="supra-metrics-v1\n";
    if(encoded.size()>512||encoded.compare(0,header.size(),header))return false;
    MetricSelection candidate;
    size_t offset=header.size();
    for(unsigned i=0;i<5;++i){
        size_t end=encoded.find('\n',offset);
        if(end==std::string::npos||end-offset<5||encoded[offset]!=static_cast<char>('0'+i)||encoded[offset+1]!='=')return false;
        size_t colon=encoded.find(':',offset+2);
        if(colon==std::string::npos||colon>=end)return false;
        const std::string id=encoded.substr(offset+2,colon-offset-2),unit=encoded.substr(colon+1,end-colon-1);
        // Reject embedded NULs, which C-string comparisons would truncate.
        if(id.find('\0')!=std::string::npos||unit.find('\0')!=std::string::npos)return false;
        if(!metricIdFromKey(id.c_str(),candidate.slots[i].metric)||
           !metricUnitFromKey(unit.c_str(),candidate.slots[i].unit))return false;
        offset=end+1;
    }
    if(offset!=encoded.size()||!candidate.valid(allowSampledCandidates))return false;
    lastGood=candidate;return true;
}
inline bool metricPreferenceOwned(const struct stat& info) {
    return S_ISREG(info.st_mode)&&info.st_nlink==1&&info.st_uid==geteuid()&&!(info.st_mode&0022)&&info.st_size>0&&info.st_size<=512;
}
inline bool readMetricSelection(const char* path,MetricSelection& lastGood,bool allowSampledCandidates=false) {
    if(!path||!*path)return false;
    struct stat before,opened;
    if(lstat(path,&before)||!metricPreferenceOwned(before))return false;
    int flags=O_RDONLY|O_NONBLOCK;
#ifdef O_NOFOLLOW
    flags|=O_NOFOLLOW;
#endif
    int fd=open(path,flags);if(fd<0)return false;
    bool same=!fstat(fd,&opened)&&metricPreferenceOwned(opened)&&opened.st_dev==before.st_dev&&opened.st_ino==before.st_ino&&opened.st_size==before.st_size;
    char data[513];ssize_t count=-1;
    if(same){do{count=read(fd,data,sizeof(data));}while(count<0&&errno==EINTR);}
    close(fd);
    if(count!=before.st_size)return false;
    return parseMetricSelection(std::string(data,static_cast<size_t>(count)),lastGood,allowSampledCandidates);
}
inline bool writeMetricSelection(const char* path,const MetricSelection& selection,bool allowSampledCandidates=false) {
    if(!path||!*path)return false;
    const std::string encoded=serializeMetricSelection(selection,allowSampledCandidates);
    if(encoded.empty())return false;
    struct stat info;MetricSelection old;
    if(!lstat(path,&info)){
        if(!readMetricSelection(path,old,allowSampledCandidates))return false;
        if(serializeMetricSelection(old,allowSampledCandidates)==encoded)return true;
    }else if(errno!=ENOENT)return false;
    char suffix[48];snprintf(suffix,sizeof(suffix),".new.%ld",static_cast<long>(getpid()));
    const std::string temporary=std::string(path)+suffix;
    int fd=open(temporary.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return false;
    size_t offset=0;bool ok=true;
    while(offset<encoded.size()){
        ssize_t count=write(fd,encoded.data()+offset,encoded.size()-offset);
        if(count<0&&errno==EINTR)continue;
        if(count<=0){ok=false;break;}
        offset+=static_cast<size_t>(count);
    }
    if(ok)ok=fsync(fd)==0;
    if(close(fd))ok=false;
    if(ok)ok=rename(temporary.c_str(),path)==0;
    if(!ok)unlink(temporary.c_str());
    return ok;
}
}
#endif
