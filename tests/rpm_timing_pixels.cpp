// Generate exact production-renderer RPM/shift reference regions for the fixture.
#include "tach_bitmap.hpp"
#include <cassert>
#include <cstdio>
int main(int argc,char** argv){
 assert(argc==2);FILE* out=fopen(argv[1],"wb");assert(out);
 for(unsigned rpm=6200;rpm<6670;++rpm){
  supra::Frame f;f.visible=true;f.rpm=rpm;f.shiftLights=rpm>=6500?5:0;
  supra::V2WideOptions o;o.dashboardStyle=1;o.shiftEnabled=true;
  std::vector<unsigned char> pixels=supra::tachBitmapV2Wide(f,o);assert(pixels.size()==230*36*4);
  assert(fwrite(&pixels[0],1,pixels.size(),out)==pixels.size());
 }
 assert(!fclose(out));
}
