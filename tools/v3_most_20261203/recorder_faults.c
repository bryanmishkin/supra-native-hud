/* Host test-only dynamic interposition. NEVER linked into target artifacts. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/statvfs.h>
#include <unistd.h>
#include <errno.h>
#include <dlfcn.h>
#ifdef __APPLE__
#define ORIGINAL(name) name
#else
#define ORIGINAL(name) dlsym(RTLD_NEXT,#name)
#endif
static int inject_space(int fd,struct statvfs *s){
 int (*real_fn)(int,struct statvfs*)=ORIGINAL(fstatvfs);int r=real_fn(fd,s);
 const char *mode=getenv("RECORDER_TEST_FAULT");
 if(mode&&!strcmp(mode,"reserve")){s->f_bavail=0;r=0;}return r;
}
static size_t inject_write(const void *p,size_t n,size_t c,FILE *f){
 size_t (*real_fn)(const void*,size_t,size_t,FILE*)=ORIGINAL(fwrite);
 const char *mode=getenv("RECORDER_TEST_FAULT");
 if(mode&&!strcmp(mode,"partial")&&fileno(f)>2&&n==1&&c>50){errno=ENOSPC;return real_fn(p,n,c/2,f);}
 return real_fn(p,n,c,f);
}
static int inject_sync(int fd){
 int (*real_fn)(int)=ORIGINAL(fsync);const char *mode=getenv("RECORDER_TEST_FAULT");
 if(mode&&!strcmp(mode,"shutdown")&&fd>2){static int count;if(++count>2)sleep(10);}
 return real_fn(fd);
}
#ifdef __APPLE__
#define INTERPOSE(a,b) __attribute__((used)) static struct {const void *new_fn,*old_fn;} pair_##b __attribute__((section("__DATA,__interpose")))={(const void*)a,(const void*)b};
INTERPOSE(inject_space,fstatvfs)
INTERPOSE(inject_write,fwrite)
INTERPOSE(inject_sync,fsync)
#else
int fstatvfs(int f,struct statvfs*s){return inject_space(f,s);}
size_t fwrite(const void*p,size_t n,size_t c,FILE*f){return inject_write(p,n,c,f);}
int fsync(int f){return inject_sync(f);}
#endif
