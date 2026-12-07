#include "shift_rpm_preference.hpp"
#include "hud_core.hpp"
#include "tach_bitmap.hpp"
#include <cassert>
#include <cstdlib>
int main(){using namespace supra;
 char dir[]="/tmp/shift-rpm-XXXXXX";assert(mkdtemp(dir));std::string p=std::string(dir)+"/rpm";
 ShiftRpmPreference pref;assert(pref.refresh(p.c_str())==6500);
 for(unsigned threshold=1000;threshold<=7000;threshold+=100){
  assert(writeShiftRpmPreference(p.c_str(),threshold));assert(pref.refresh(p.c_str())==threshold);
  for(int delta=-1;delta<=1;++delta){
   Config c;c.maxRpm=7000;c.shiftRpm=pref.refresh(p.c_str());c.thresholdsValidated=true;
   Input in;in.connected=in.ownershipConfirmed=in.overlayStateKnown=true;in.rpm.valid=true;in.rpm.value=threshold+delta;in.rpm.at=1000;
   HudCore core(c);Update u=core.update(in,1000);assert(u.action==Present);assert((u.frame.shiftLights==5)==(delta>=0));
   for(int mode=0;mode<2;++mode){V2WideOptions o;o.shiftMode=mode?V2WideOptions::Flash:V2WideOptions::Steady;o.nowMs=1000;V2ShiftPhase phase;phase.apply(u.frame,o);std::vector<unsigned char> image=tachBitmapV2Wide(u.frame,o);unsigned center=(3*230+220)*4+2;assert(image[center]==(delta>=0?255:30));
    o.nowMs+=125;phase.apply(u.frame,o);image=tachBitmapV2Wide(u.frame,o);assert(image[center]==(delta>=0&&!mode?255:30));}
   V2WideOptions off;off.shiftEnabled=false;off.nowMs=1000;V2ShiftPhase phase;phase.apply(u.frame,off);assert(!off.shiftPhaseValid);std::vector<unsigned char> blank=tachBitmapV2Wide(u.frame,off);V2WideOptions enabled=off;enabled.shiftEnabled=true;std::vector<unsigned char> normal=tachBitmapV2Wide(u.frame,enabled);for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(y<1||y>=8||x<215||x>=229)for(unsigned ch=0;ch<4;++ch)assert(blank[(y*230+x)*4+ch]==normal[(y*230+x)*4+ch]);for(unsigned y=1;y<8;++y)for(unsigned x=215;x<229;++x)for(unsigned ch=0;ch<3;++ch)assert(blank[(y*230+x)*4+ch]==0);
  }
 }
 assert(!writeShiftRpmPreference(p.c_str(),6501));assert(!writeShiftRpmPreference(p.c_str(),7100));
 int fd=open(p.c_str(),O_TRUNC|O_WRONLY);assert(fd>=0);assert(write(fd,"oops\n",5)==5);close(fd);assert(pref.refresh(p.c_str())==7000);ShiftRpmPreference restarted;assert(restarted.refresh(p.c_str())==6500);assert(!writeShiftRpmPreference(p.c_str(),6500));
 unlink(p.c_str());assert(!symlink("/dev/null",p.c_str()));unsigned v=0;assert(!readShiftRpmPreference(p.c_str(),v));assert(!writeShiftRpmPreference(p.c_str(),6500));unlink(p.c_str());rmdir(dir);
}
