#include "tach_bitmap.hpp"
#include "display_profile.hpp"
#include <algorithm>
#include <cassert>
#include <set>
#include <fstream>
using namespace supra;
typedef std::vector<unsigned char> Pixels;
static void raw(const std::string& path,const std::string& bytes){int fd=open(path.c_str(),O_CREAT|O_TRUNC|O_WRONLY,0600);assert(fd>=0);assert(write(fd,bytes.data(),bytes.size())==(ssize_t)bytes.size());assert(!close(fd));}
static bool has(const Pixels& p,unsigned r,unsigned g,unsigned b){for(unsigned n=0;n<p.size();n+=4)if(p[n]==b&&p[n+1]==g&&p[n+2]==r)return true;return false;}
int main(int argc,char** argv){
 assert(argc==1||argc==2);char dir[]="/tmp/tach-warning-XXXXXX";assert(mkdtemp(dir));std::string path=std::string(dir)+"/profile";
 DisplayProfile old;old.color=5;old.slots[0]=MetricOil;raw(path,encodeDisplayProfile(old,true));DisplayProfile got;assert(readDisplayProfile(path.c_str(),got)&&got==old);
 got.warningColors[1]=11;assert(writeDisplayProfile(path.c_str(),got));DisplayProfile reread;assert(readDisplayProfile(path.c_str(),reread)&&reread==got);
 const std::string invalid[]={"warnings=1,2\n","warnings=1,2,13\n","warnings=01,2,3\n","warnings=1,2,3\nextra=1\n","warnings=1,2,3\n\n"};
 for(unsigned i=0;i<5;++i){raw(path,encodeDisplayProfile(old,true)+invalid[i]);assert(!readDisplayProfile(path.c_str(),got)&&got==reread);assert(!writeDisplayProfile(path.c_str(),old));}
 unlink(path.c_str());assert(!rmdir(dir));
 Frame f;f.visible=true;f.rpm=7000;f.shiftLights=5;V2WideOptions o;o.shiftEnabled=false;o.nowMs=1000;
 const unsigned colors[3][3]={{255,170,55},{255,115,40},{255,70,70}};
 for(unsigned layout=1;layout<=3;++layout){o.dashboardStyle=layout;o.warningColors[0]=4;o.warningColors[1]=7;o.warningColors[2]=6;
  Pixels base=tachBitmapV2Wide(f,o);std::set<unsigned> changed;
  for(unsigned band=0;band<3;++band){assert(has(base,colors[band][0],colors[band][1],colors[band][2]));std::set<Pixels> variants;unsigned saved=o.warningColors[band];
   for(unsigned color=0;color<13;++color){o.warningColors[band]=color;Pixels p=tachBitmapV2Wide(f,o);variants.insert(p);
    for(unsigned n=3;n<p.size();n+=4)assert(p[n]==255);
   }assert(variants.size()==13);o.warningColors[band]=12;Pixels altered=tachBitmapV2Wide(f,o);
   for(unsigned n=0;n<base.size();n+=4)if(!std::equal(base.begin()+n,base.begin()+n+4,altered.begin()+n)){assert(!changed.count(n));changed.insert(n);
    unsigned x=n/4%230,y=n/4/230;if(layout==1)assert(x<213&&y<10);else if(layout==2)assert(y<7);else assert(x<36);
   }
   o.warningColors[band]=99;assert(tachBitmapV2Wide(f,o)==base);o.warningColors[band]=saved;
  }assert(!changed.empty());
  f.rpm=0;Pixels idle=tachBitmapV2Wide(f,o);for(unsigned b=0;b<3;++b)assert(has(idle,colors[b][0]/7,colors[b][1]/7,colors[b][2]/7));f.rpm=7000;
  if(argc==2){char file[80];snprintf(file,sizeof(file),"/warnings-layout-%u.bgra",layout);std::ofstream out((std::string(argv[1])+file).c_str(),std::ios::binary);out.write((const char*)&base[0],base.size());assert(out);}
  // Orbit's existing active shift flash overrides the arc; other layouts
  // retain their separately drawn lamp/brackets. Warning choices do not
  // change the active shift indication in any layout.
  o.shiftEnabled=true;o.shiftMode=V2WideOptions::Flash;o.shiftPhaseValid=true;o.shiftOnsetMs=1000;Pixels on=tachBitmapV2Wide(f,o);
  o.warningColors[0]=o.warningColors[1]=o.warningColors[2]=11;Pixels custom=tachBitmapV2Wide(f,o);
  if(layout==3)assert(on==custom);
  else for(unsigned y=0;y<36;++y)for(unsigned x=0;x<230;++x)if(layout==1?x>=215:(x>=97&&x<=133))for(unsigned c=0;c<4;++c)assert(on[4*(y*230+x)+c]==custom[4*(y*230+x)+c]);
  o.nowMs=1125;assert(tachBitmapV2Wide(f,o)!=custom);o.nowMs=1000;o.shiftEnabled=false;
 }
 puts("117 warning color/layout combinations; disjoint warning pixels; defaults/dimming; shift preservation; strict legacy-profile migration passed");
}
