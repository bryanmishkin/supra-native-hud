/* Read-only native GP startup observations. No writes or forced execution.
 * Fixed receiver identity is checked by the boot wrapper. Diagnostic only. */
#include <qemu-plugin.h>
#include <glib.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
QEMU_PLUGIN_EXPORT int qemu_plugin_version=QEMU_PLUGIN_VERSION;
/* Application image maps at0x10000; physical load address is not its VA. */
static FILE *out;static GByteArray *scratch;static struct qemu_plugin_register *regs[5];static unsigned count;
static struct Point {uint32_t pc;const char *name;} points[]={
 {0x13ac3a,"request-mode-result"},{0x13ac4a,"request-enable-result"},{0x1391b0,"request-irq"},{0x139160,"request-arm"},{0x1390d0,"ready-publish"},{0x138dac,"event-publish"},{0x139214,"spi-complete"},
 {0x1392a8,"packet-start"},{0x1392f8,"ack-start"},{0x13939a,"packet-dispatch"}};
static void event(unsigned cpu,void *data){
 if(cpu)return;if(++count>12000){if(count==12001)fprintf(out,"{\"truncated\":true}\n");return;}struct Point*p=data;uint32_t v[5];
 for(int i=0;i<5;i++){g_byte_array_set_size(scratch,0);if(!regs[i]||!qemu_plugin_read_register(regs[i],scratch)||scratch->len!=4)abort();memcpy(&v[i],scratch->data,4);v[i]=GUINT32_FROM_LE(v[i]);}
 struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);
 fprintf(out,"{\"kind\":\"%s\",\"pc\":%u,\"host_ns\":%llu,\"registers\":[%u,%u,%u,%u],\"lr\":%u,\"state\":\"",p->name,p->pc,(unsigned long long)ts.tv_sec*1000000000+ts.tv_nsec,v[0],v[1],v[2],v[3],v[4]);
 if(!qemu_plugin_read_memory_vaddr(0xd39048,scratch,44)||scratch->len!=44)abort();
 for(unsigned i=0;i<scratch->len;i++)fprintf(out,"%02x",scratch->data[i]);
 fprintf(out,"\",\"received\":\"");
 if(!qemu_plugin_read_memory_vaddr(0xd09ec0,scratch,64)||scratch->len!=64)abort();
 for(unsigned i=0;i<scratch->len;i++)fprintf(out,"%02x",scratch->data[i]);fprintf(out,"\"}\n");
}
static void init(unsigned cpu,void *data){(void)data;if(cpu)return;GArray*a=qemu_plugin_get_registers();for(unsigned i=0;i<a->len;i++){qemu_plugin_reg_descriptor*d=&g_array_index(a,qemu_plugin_reg_descriptor,i);for(int j=0;j<5;j++){char n[3]={'r','0'+j,0};if(j==4)strcpy(n,"lr");if(!strcmp(d->name,n))regs[j]=d->handle;}}g_array_free(a,TRUE);scratch=g_byte_array_new();}
static void translate(struct qemu_plugin_tb*tb,void*data){(void)data;for(size_t i=0;i<qemu_plugin_tb_n_insns(tb);i++){struct qemu_plugin_insn*x=qemu_plugin_tb_get_insn(tb,i);uint64_t pc=qemu_plugin_insn_vaddr(x);for(unsigned j=0;j<sizeof(points)/sizeof(points[0]);j++)if(pc==points[j].pc)qemu_plugin_register_vcpu_insn_exec_cb(x,event,QEMU_PLUGIN_CB_R_REGS,&points[j]);}}
static void finish(void*data){(void)data;fprintf(out,"{\"kind\":\"trace-end\"}\n");fclose(out);}
QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id,const qemu_info_t*info,int argc,char**argv){if(argc!=1||strncmp(argv[0],"out=",4)||strcmp(info->target_name,"arm"))return -1;out=fopen(argv[0]+4,"wx");if(!out)return -1;setvbuf(out,0,_IOLBF,0);qemu_plugin_register_vcpu_init_cb(id,init,0);qemu_plugin_register_vcpu_tb_trans_cb(id,translate,0);qemu_plugin_register_atexit_cb(id,finish,0);return 0;}
