// Execute the retained native-derived serializer; no receiver memory operations.
#include "native_metadata_record.hpp"
#include <cstdio>
#include <cstdlib>
int main(int argc,char** argv){
 if(argc!=3)return 2;
 unsigned type=unsigned(strtoul(argv[2],0,10));if(type!=4402&&type!=8402)return 2;
 FILE* f=fopen(argv[1],"wbx");if(!f)return 3;
 unsigned char b[84];
 for(unsigned n=0;n<65536;++n){
  supra_pip::MetadataInput m={type,n,0x0f000004,0,1};
  if(!supra_pip::native_metadata_bgra_framebuffer(b,sizeof(b),m)||fwrite(b,1,84,f)!=84){fclose(f);return 4;}
 }
 return fclose(f)?5:0;
}
