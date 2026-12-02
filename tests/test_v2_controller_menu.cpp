#include "v2_controller_menu.hpp"
#include <cassert>
#include <cstring>
using namespace supra;
struct Fixture {
 V2ControllerMenu menu;nbt::most::View m;unsigned char r[8],k[8];uint64_t time;
 Fixture():time(1000){std::memset(&m,0,sizeof(m));std::memset(r,0,8);std::memset(k,0,8);r[7]=255;k[7]=7;m.varTag=2;m.src=0x1234;m.dst=0x205e;m.fblock=0xe5;m.inst=3;m.op=12;rot();key();}
 bool send(bool focus=true){return menu.feed(m,0x1234,0x205e,3,++time,true,true,focus);}
 bool rot(){m.fkt=0xc46;m.len=8;m.data=r;++r[0];return send();}
 void key(){m.fkt=0xc47;m.len=7;m.data=k;send();}
 void open(){k[2]=1;key();assert(menu.visible());k[2]=0;key();}
 void flash(){++r[2];rot();}
 bool confirm(){r[3]=1;rot();r[3]=0;return rot();}
};
int main(){
 Fixture f;f.open();f.flash();assert(f.confirm());assert(f.menu.saved()==V2WideOptions::Flash);
 // Cancelled selection must not overwrite the saved mode.
 f.open();--f.r[2];f.rot();f.k[1]=1;f.key();assert(!f.menu.visible()&&f.menu.saved()==V2WideOptions::Flash);
 // No controller focus means no menu, even with valid display ownership.
 Fixture no;no.m.data=no.k;no.k[2]=1;no.send(false);assert(!no.menu.visible());
 for(unsigned loss=0;loss<3;++loss){Fixture a;a.open();a.flash();a.menu.tick(++a.time,loss!=0,loss!=1,loss!=2);assert(!a.menu.visible()&&a.menu.saved()==V2WideOptions::Steady);assert(!a.confirm());}
 // Reconnect/first held packet does not manufacture a click.
 Fixture held;held.menu.disconnect();held.r[3]=1;held.rot();held.key();held.open();held.r[3]=0;assert(!held.rot());assert(held.menu.visible());
 // Duplicate packet cannot confirm or extend freshness.
 Fixture duplicate;duplicate.open();duplicate.r[3]=1;duplicate.rot();duplicate.r[3]=0;assert(!duplicate.send());assert(duplicate.menu.visible());
 duplicate.time+=301;assert(!duplicate.rot());assert(!duplicate.menu.visible());
 // Wrong identities do not operate the menu; malformed matching packets cancel.
 for(unsigned field=0;field<4;++field){Fixture a;a.m.fkt=0xc47;a.m.data=a.k;a.m.len=7;a.k[2]=1;
  if(field==0)++a.m.src;if(field==1)++a.m.dst;if(field==2)++a.m.inst;if(field==3)++a.m.fblock;
  a.send();assert(!a.menu.visible());}
 for(unsigned n=0;n<10;++n){if(n==8)continue;Fixture a;a.open();a.m.fkt=0xc46;a.m.data=a.r;a.m.len=n;a.send();assert(!a.menu.visible());}
 Fixture bad;bad.open();bad.r[3]=2;bad.rot();assert(!bad.menu.visible());
 Fixture jump;jump.open();jump.r[2]=20;jump.rot();assert(!jump.menu.visible());
 Fixture clock;clock.open();clock.time-=100;clock.rot();assert(!clock.menu.visible());
 // Counter and detent wrap remains one forward step.
 Fixture wrap;wrap.menu.disconnect();wrap.r[0]=254;wrap.r[1]=255;wrap.r[2]=255;wrap.rot();wrap.key();wrap.open();wrap.r[1]=wrap.r[2]=0;wrap.rot();assert(wrap.confirm());assert(wrap.menu.saved()==V2WideOptions::Flash);
 // C47 and C4F duplicate hard-key state does not reopen after cancellation.
 Fixture keys;keys.open();keys.k[1]=1;keys.key();keys.m.fkt=0xc4f;keys.m.len=8;keys.send();assert(!keys.menu.visible());
 Fixture timeout;timeout.open();timeout.menu.tick(timeout.time+10000,true,true,true);assert(!timeout.menu.visible());
}
