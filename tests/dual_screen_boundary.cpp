// Explicit host Screen boundary model. The production ScreenOutput code calls
// these functions unchanged. This is NOT native Screen or physical video DMA.
// Captures exactly the posted backing for the existing paired receiver input.
#include <map>
#include <vector>
#include <cstring>
#include <cstdlib>
#include <cstdio>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
static std::map<int,std::vector<int> > properties;
static std::vector<unsigned char> pixels(800*480*4);
static bool ctx=false,win=false;static int output=2;static unsigned posts=0;
extern "C" {
int screen_create_context(void** c,int flags){if(ctx||flags!=1)return -1;ctx=true;*c=&ctx;return 0;}
int screen_destroy_context(void*){if(win)return -1;ctx=false;return 0;}
int screen_get_context_property_iv(void*,int p,int* v){if(p!=59)return -1;*v=2;return 0;}
int screen_get_context_property_pv(void*,int p,void** v){if(p!=60)return -1;v[0]=&ctx;v[1]=&output;return 0;}
int screen_get_display_property_iv(void* d,int p,int* v){if(p!=40)return -1;v[0]=d==&output?800:1440;v[1]=d==&output?480:540;return 0;}
int screen_create_window(void** w,void*){if(!ctx||win)return -1;win=true;*w=&win;properties.clear();return 0;}
int screen_destroy_window(void*){win=false;const char* path=getenv("SUPRA_DUAL_TEST_SCREEN_FILE");if(path)unlink(path);return 0;}
int screen_set_window_property_iv(void*,int p,const int* v){unsigned n=p==5||p==35||p==40||p==42?2:1;properties[p]=std::vector<int>(v,v+n);return 0;}
int screen_set_window_property_pv(void*,int p,void** v){return p==11&&*v==&output?0:-1;}
int screen_set_window_property_cv(void*,int p,int n,const char* s){return p==20&&n>0&&s?0:-1;}
int screen_get_window_property_iv(void*,int p,int* v){if(p==53){*v=1;return 0;}if(p==17){*v=2;return 0;}if(!properties.count(p))return -1;memcpy(v,&properties[p][0],properties[p].size()*sizeof(int));return 0;}
int screen_get_window_property_pv(void*,int p,void** v){if(p==11){*v=&output;return 0;}if(p==37){v[0]=&pixels;return 0;}return -1;}
int screen_create_window_buffers(void*,int n){return n==2?0:-1;}
int screen_get_buffer_property_iv(void*,int p,int* v){if(p==44){*v=3200;return 0;}if(p==5){v[0]=800;v[1]=480;return 0;}if(p==14){*v=8;return 0;}return -1;}
int screen_get_buffer_property_pv(void*,int p,void** v){if(p!=34)return -1;*v=&pixels[0];return 0;}
int screen_post_window(void*,void*,int n,const int* rect,int flags){
 if(n!=1||rect[0]||rect[1]||rect[2]!=800||rect[3]!=480||flags)return -1;
 const char* path=getenv("SUPRA_DUAL_TEST_SCREEN_FILE");if(!path)return -1;
 const char* delay=getenv("SUPRA_DUAL_TEST_SCREEN_DELAY_MS");if(delay&&posts>3)usleep(strtoul(delay,0,10)*1000);
 const char* failure=getenv("SUPRA_DUAL_TEST_SCREEN_FAIL_AFTER");if(failure&&posts>=strtoul(failure,0,10))return -1;
 char temp[1024];if(snprintf(temp,sizeof(temp),"%s.new.%ld",path,(long)getpid())>=int(sizeof(temp)))return -1;
 int fd=open(temp,O_WRONLY|O_CREAT|O_EXCL,0600);if(fd<0)return -1;size_t done=0;
 while(done<pixels.size()){ssize_t got=write(fd,&pixels[done],pixels.size()-done);if(got>0)done+=got;else if(got<0&&errno==EINTR)continue;else break;}
 bool ok=close(fd)==0&&done==pixels.size()&&rename(temp,path)==0;if(!ok)unlink(temp);++posts;return ok?0:-1;
}
int screen_flush_context(void*,int){return 0;}
}
