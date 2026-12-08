#include "appearance_preference.hpp"
#include <cassert>
#include <stdlib.h>

static void rawFile(const std::string& path,const char* bytes,size_t length) {
    unlink(path.c_str());
    int fd=open(path.c_str(),O_WRONLY|O_CREAT|O_EXCL,0600);assert(fd>=0);
    assert(write(fd,bytes,length)==(ssize_t)length);assert(close(fd)==0);
}
int main() {
    using namespace supra;
    char directory[]="/tmp/supra-appearance-test-XXXXXX";assert(mkdtemp(directory));
    const std::string style=std::string(directory)+"/style",color=std::string(directory)+"/color";
    unsigned value=99;DashboardStylePreference styles;TachColorPreference colors;
    assert(styles.refresh(style.c_str())==V2StyleBasic&&colors.refresh(color.c_str())==V2ColorCyan);
    assert(!readDashboardStylePreference(style.c_str(),value)&&value==99);
    assert(!readTachColorPreference(0,value)&&!writeTachColorPreference(0,0));
    for(unsigned i=0;i<=V2StyleConverge;++i){assert(writeDashboardStylePreference(style.c_str(),i));assert(styles.refresh(style.c_str())==i);}
    for(unsigned i=0;i<=V2ColorPurple;++i){assert(writeTachColorPreference(color.c_str(),i));assert(colors.refresh(color.c_str())==i);}
    assert(!writeDashboardStylePreference(style.c_str(),3));assert(!writeTachColorPreference(color.c_str(),6));
    assert(!writeDashboardStylePreference(style.c_str(),~0u));assert(!writeTachColorPreference(color.c_str(),~0u));
    assert(styles.refresh(style.c_str())==V2StyleConverge&&colors.refresh(color.c_str())==V2ColorPurple);

    const char* malformed[]={"","0","00\n","-1\n","3\n","9\n","2\r","2\nextra","garbage"};
    for(unsigned i=0;i<sizeof(malformed)/sizeof(malformed[0]);++i){
        rawFile(style,malformed[i],strlen(malformed[i]));value=99;
        assert(!readDashboardStylePreference(style.c_str(),value)&&value==99);
        assert(styles.refresh(style.c_str())==V2StyleConverge);
        assert(!writeDashboardStylePreference(style.c_str(),V2StyleBasic));
    }
    const char nul[]={'1','\0'};rawFile(style,nul,sizeof(nul));assert(styles.refresh(style.c_str())==V2StyleConverge);
    rawFile(color,"6\n",2);assert(colors.refresh(color.c_str())==V2ColorPurple);
    DashboardStylePreference freshStyle;TachColorPreference freshColor;
    assert(freshStyle.refresh(style.c_str())==V2StyleBasic&&freshColor.refresh(color.c_str())==V2ColorCyan);

    rawFile(style,"1\n",2);assert(chmod(style.c_str(),0666)==0);
    assert(!readDashboardStylePreference(style.c_str(),value));assert(!writeDashboardStylePreference(style.c_str(),0));
    assert(chmod(style.c_str(),0600)==0);assert(readDashboardStylePreference(style.c_str(),value)&&value==1);
    struct stat st;assert(!stat(style.c_str(),&st)&&st.st_uid==geteuid()&&(st.st_mode&0777)==0600);
    const std::string linkPath=std::string(directory)+"/other";
    assert(!link(style.c_str(),linkPath.c_str()));assert(!readDashboardStylePreference(style.c_str(),value));
    assert(!writeDashboardStylePreference(style.c_str(),0));unlink(linkPath.c_str());
    unlink(style.c_str());assert(!symlink(color.c_str(),style.c_str()));
    assert(!readDashboardStylePreference(style.c_str(),value));assert(!writeDashboardStylePreference(style.c_str(),0));
    unlink(style.c_str());assert(!mkfifo(style.c_str(),0600));
    assert(!readDashboardStylePreference(style.c_str(),value));assert(!writeDashboardStylePreference(style.c_str(),0));
    unlink(style.c_str());assert(!mkdir(style.c_str(),0700));
    assert(!readDashboardStylePreference(style.c_str(),value));assert(!writeDashboardStylePreference(style.c_str(),0));
    assert(!rmdir(style.c_str()));

    assert(writeDashboardStylePreference(style.c_str(),V2StyleOrbit));
    char suffix[40];snprintf(suffix,sizeof(suffix),".new.%ld",(long)getpid());
    const std::string temporary=style+suffix;
    rawFile(temporary,"owned elsewhere",15);
    assert(!writeDashboardStylePreference(style.c_str(),V2StyleBasic));
    assert(readDashboardStylePreference(style.c_str(),value)&&value==V2StyleOrbit);
    assert(access(temporary.c_str(),F_OK)==0);unlink(temporary.c_str());
    assert(writeDashboardStylePreference(style.c_str(),V2StyleBasic));
    assert(styles.refresh(style.c_str())==V2StyleBasic);
    unlink(style.c_str());unlink(color.c_str());
    assert(styles.refresh(style.c_str())==V2StyleBasic&&colors.refresh(color.c_str())==V2ColorPurple);
    assert(!rmdir(directory));
}
