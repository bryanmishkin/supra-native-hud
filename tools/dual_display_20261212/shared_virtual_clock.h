/* Isolated paired-emulator clock experiment. The function processor remains
 * the instruction-clock source. Graphics virtual timers/counters follow that
 * source, with their own boot epoch. No guest instruction, register, validation
 * result, frame payload, or watchdog setting is changed.
 *
 * This control supports an uninterrupted owned run only. Pause/migration/replay
 * and physical-time calibration are not established.
 */
#include <pthread.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
struct SupraClockPage { uint64_t magic, ns, pid, reserved; };
static struct SupraClockPage *supra_clock_page;
static int supra_clock_role;
static uint64_t supra_clock_epoch;
static pthread_once_t supra_clock_once=PTHREAD_ONCE_INIT;
static pthread_mutex_t supra_clock_mutex=PTHREAD_MUTEX_INITIALIZER;
static void supra_clock_error(const char *why)
{
    fprintf(stderr,"supra-shared-clock: %s\n",why);abort();
}
static void supra_clock_init(void)
{
    const char *path=getenv("SUPRA_SHARED_CLOCK"),*role=getenv("SUPRA_SHARED_CLOCK_ROLE");
    if(!path&&!role)return;
    if(!path||!role)supra_clock_error("incomplete clock configuration");
    supra_clock_role=!strcmp(role,"source")?1:!strcmp(role,"follower")?2:0;
    if(!supra_clock_role)supra_clock_error("unknown role");
    int f=open(path,(supra_clock_role==1?O_RDWR|O_CREAT|O_EXCL:O_RDONLY)|O_NOFOLLOW,0600);
    if(f<0)supra_clock_error("cannot open unique owned clock");
    if(supra_clock_role==1&&ftruncate(f,sizeof(struct SupraClockPage)))supra_clock_error("cannot size clock");
    struct stat st;
    if(fstat(f,&st)||!S_ISREG(st.st_mode)||st.st_uid!=geteuid()||(st.st_mode&0077)||st.st_size!=sizeof(struct SupraClockPage))supra_clock_error("unexpected clock identity");
    supra_clock_page=mmap(NULL,sizeof(*supra_clock_page),PROT_READ|(supra_clock_role==1?PROT_WRITE:0),MAP_SHARED,f,0);close(f);
    if(supra_clock_page==MAP_FAILED||!__atomic_is_lock_free(8,&supra_clock_page->ns))supra_clock_error("clock mapping/atomic unavailable");
    if(supra_clock_role==1){
        supra_clock_page->pid=getpid();supra_clock_page->ns=0;
        __atomic_store_n(&supra_clock_page->magic,UINT64_C(0x5355505241434c31),__ATOMIC_RELEASE);
    }else{
        if(__atomic_load_n(&supra_clock_page->magic,__ATOMIC_ACQUIRE)!=UINT64_C(0x5355505241434c31))supra_clock_error("uninitialized clock source");
        supra_clock_epoch=__atomic_load_n(&supra_clock_page->ns,__ATOMIC_ACQUIRE);
    }
    fprintf(stderr,"supra-shared-clock: role=%s epoch_ns=%llu source_pid=%llu\n",role,(unsigned long long)supra_clock_epoch,(unsigned long long)supra_clock_page->pid);
}
static int64_t supra_virtual_clock_ns(void)
{
    if(pthread_once(&supra_clock_once,supra_clock_init))supra_clock_error("initialization failed");
    if(!supra_clock_role)return cpus_get_virtual_clock();
    if(supra_clock_role==1){
        pthread_mutex_lock(&supra_clock_mutex);
        int64_t value=cpus_get_virtual_clock();
        if(value<0||(uint64_t)value<__atomic_load_n(&supra_clock_page->ns,__ATOMIC_RELAXED))supra_clock_error("source clock regressed");
        __atomic_store_n(&supra_clock_page->ns,(uint64_t)value,__ATOMIC_RELEASE);
        pthread_mutex_unlock(&supra_clock_mutex);return value;
    }
    uint64_t now=__atomic_load_n(&supra_clock_page->ns,__ATOMIC_ACQUIRE);
    if(now<supra_clock_epoch||now-supra_clock_epoch>INT64_MAX)supra_clock_error("follower clock invalid");
    return (int64_t)(now-supra_clock_epoch);
}
