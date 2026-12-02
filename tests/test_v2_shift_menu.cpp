#include "v2_shift_menu.hpp"
#include <cassert>
int main(){
 using namespace supra;V2ShiftMenu menu;V2WideOptions out;
 assert(!menu.open(100,false,true)&&!menu.open(100,true,false));
 assert(menu.open(100,true,true));menu.apply(out);assert(out.menu&&out.shiftMode==V2WideOptions::Steady);
 assert(menu.rotate(3,200,true,true));menu.apply(out);assert(out.shiftMode==V2WideOptions::Flash&&menu.saved()==V2WideOptions::Steady);
 menu.cancel();menu.apply(out);assert(!out.menu&&out.shiftMode==V2WideOptions::Steady);
 assert(menu.open(300,true,true)&&menu.rotate(1,301,true,true)&&menu.confirm(302,true,true));
 assert(menu.saved()==V2WideOptions::Flash&&!menu.visible());assert(!menu.confirm(303,true,true));
 assert(menu.open(400,true,true));menu.rotate(-1,401,true,true);menu.tick(10400,true,true);assert(menu.visible());menu.tick(10401,true,true);assert(!menu.visible()&&menu.saved()==V2WideOptions::Flash);
 assert(menu.open(20000,true,true));menu.rotate(-1,20001,true,true);assert(!menu.confirm(20002,true,false)&&menu.saved()==V2WideOptions::Flash);
 assert(menu.open(30000,true,true));menu.rotate(-1,30001,true,true);assert(!menu.confirm(30002,false,true));
 assert(menu.open(40000,true,true));menu.tick(39999,true,true);assert(!menu.visible());
 assert(!menu.rotate(1,50000,true,true));
 assert(menu.open(60000,true,true));assert(!menu.rotate(0,60001,true,true));menu.tick(70000,true,true);assert(!menu.visible());
}
