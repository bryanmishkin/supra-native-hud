/* Read-only observation of the retained FP's display-source state machine.
 * No guest writes, calls, state substitution, or scheduling changes.
 */
#include <qemu-plugin.h>
#include <glib.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
QEMU_PLUGIN_EXPORT int qemu_plugin_version=QEMU_PLUGIN_VERSION;
static FILE *out;static GByteArray *scratch;static struct qemu_plugin_register *r0;
static struct Point {uint32_t pc;const char *name;uint32_t last[7];unsigned calls;uint64_t last_ns;} points[]={
 {0x107f07a,"start-channel-status",{0},0,0},
 {0x107f27a,"stop-channel-status",{0},0,0},
 {0x107f13a,"start-status-callback",{0},0,0},
 {0x107f5b0,"stop-status-callback",{0},0,0}};
static uint32_t word(uint32_t a){if(!qemu_plugin_read_memory_vaddr(a,scratch,4)||scratch->len!=4)return 0xffffffff;uint32_t v;memcpy(&v,scratch->data,4);return GUINT32_FROM_LE(v);}
static void event(unsigned cpu,void *data){
 if(cpu)return;struct Point *p=data;uint32_t v[7];g_byte_array_set_size(scratch,0);
 if(!r0||!qemu_plugin_read_register(r0,scratch)||scratch->len!=4)abort();memcpy(&v[0],scratch->data,4);v[0]=GUINT32_FROM_LE(v[0]);
 const uint32_t addresses[]={0x1cf00,0x1cefc,0xcf38,0xcf6c,0xcf80,0xcf84};
 for(unsigned i=0;i<6;i++)v[i+1]=word(addresses[i]);
 struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);uint64_t now=(uint64_t)ts.tv_sec*1000000000+ts.tv_nsec;++p->calls;
 if(p->last_ns&&now-p->last_ns<1000000000&&!memcmp(v,p->last,sizeof(v)))return;
 p->last_ns=now;memcpy(p->last,v,sizeof(v));
 fprintf(out,"{\"kind\":\"%s\",\"pc\":%u,\"host_ns\":%llu,\"calls\":%u,\"values\":[",p->name,p->pc,(unsigned long long)now,p->calls);
 for(unsigned i=0;i<7;i++)fprintf(out,"%s%u",i?",":"",v[i]);fprintf(out,"]}\n");
}
static void init(unsigned cpu,void *data){(void)data;if(cpu)return;GArray *a=qemu_plugin_get_registers();for(unsigned i=0;i<a->len;i++){qemu_plugin_reg_descriptor*d=&g_array_index(a,qemu_plugin_reg_descriptor,i);if(!strcmp(d->name,"r0"))r0=d->handle;}g_array_free(a,TRUE);scratch=g_byte_array_new();}
static void translate(struct qemu_plugin_tb *tb,void *data){(void)data;for(size_t i=0;i<qemu_plugin_tb_n_insns(tb);i++){struct qemu_plugin_insn *insn=qemu_plugin_tb_get_insn(tb,i);uint64_t pc=qemu_plugin_insn_vaddr(insn);for(unsigned j=0;j<sizeof(points)/sizeof(points[0]);j++)if(pc==points[j].pc)qemu_plugin_register_vcpu_insn_exec_cb(insn,event,QEMU_PLUGIN_CB_R_REGS,&points[j]);}}
static void finish(void *data){(void)data;fprintf(out,"{\"kind\":\"trace-end\"}\n");fclose(out);}
QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id,const qemu_info_t *info,int argc,char **argv){if(argc!=1||strncmp(argv[0],"out=",4)||strcmp(info->target_name,"arm"))return -1;out=fopen(argv[0]+4,"wx");if(!out)return -1;setvbuf(out,0,_IOLBF,0);qemu_plugin_register_vcpu_init_cb(id,init,0);qemu_plugin_register_vcpu_tb_trans_cb(id,translate,0);qemu_plugin_register_atexit_cb(id,finish,0);return 0;}
