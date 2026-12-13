/* Observation-only QEMU plugin for the pinned 008 capture lifecycle.
 * No guest writes, calls, return substitutions, breakpoints or forced scheduling.
 * Trace overhead remains measurable; untraced acceptance is separate.
 */
#include <qemu-plugin.h>
#include <glib.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;
static FILE *out;
static struct qemu_plugin_register *registers[7];
static GByteArray *scratch;
static uint32_t handle, activity;
static unsigned count, frames, phase;
static const struct Point {uint32_t pc; const char *name;} points[]={
 {0x13ced4,"factory-capture-control"},
 {0x18c738,"capture-start-enter"},{0x18c74c,"port-start-return"},
 {0x10e8f2,"capture-start-return"},{0x18c76a,"capture-stop-enter"},
#ifdef SUPRA_TRACE_LIFECYCLE_ONLY
 {0x10ec9c,"capture-stop-return"},{0x10c172,"stop-reset-return"},
 {0x10c182,"stop-drain-return"}};
#else
 {0x10ec9c,"capture-stop-return"},{0x10c816,"port-async-enter"},
 {0x10c81a,"port-async-return"},{0x10c16e,"stop-reset-enter"},
 {0x10c172,"stop-reset-return"},{0x10c17e,"stop-drain-enter"},
 {0x10c182,"stop-drain-return"},{0x10c130,"port-stop-enter"},
 {0x10c1ae,"port-stop-state-clear"},
 {0x408bdc5a,"kernel-async-enter"},{0x408bdd22,"kernel-async-state-check"},
 {0x408be08a,"kernel-async-return"},{0x408bd920,"kernel-activity-clear-enter"}};
#endif
static uint32_t reg(unsigned n) {
 g_byte_array_set_size(scratch,0);
 if(!registers[n] || !qemu_plugin_read_register(registers[n],scratch)||scratch->len!=4) abort();
 uint32_t v;memcpy(&v,scratch->data,4);return GUINT32_FROM_LE(v);
}
static uint32_t word(uint32_t address) {
 if(!qemu_plugin_read_memory_vaddr(address,scratch,4)||scratch->len!=4) return 0xffffffff;
 uint32_t v;memcpy(&v,scratch->data,4);return GUINT32_FROM_LE(v);
}
static void event(unsigned cpu,void *data) {
 const struct Point *p=data;
 if(cpu!=0)return;
#ifdef SUPRA_TRACE_LIFECYCLE_ONLY
 {
 /* No ordinary frame callbacks or object reads: correlate actual lifecycle
  * returns with native FP source writes. Observed timing remains separate
  * from untraced qualification and is not physical timing. */
 if(++count>12000)return;
 struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);
 fprintf(out,"{\"kind\":\"%s\",\"pc\":%u,\"host_ns\":%llu,\"r\":[%u]}\n",
 p->name,p->pc,(unsigned long long)ts.tv_sec*1000000000+ts.tv_nsec,reg(0));
 return;
 }
#endif
 if(p->pc==0x18c738)phase=2;
 if(p->pc==0x18c76a)phase=3;
 /* Do not dump ordinary per-frame rearm. Keep shutdown and post-stop rearm
  * observable without a full state read on every normal capture callback. */
 if(p->pc==0x408bdc5a&&phase==1){++frames;return;}
 if((p->pc==0x408bdd22||p->pc==0x408be08a)&&phase==1)return;
 if(p->pc==0x408bdc5a){
  /* Capture's exact native event handle; other activities are not our trace. */
  if(!handle||reg(1)!=0x294)return;
  activity=reg(0);
 }
 if((p->pc==0x408bdd22||p->pc==0x408be08a)&&(!activity||reg(5)!=activity))return;
 if(p->pc==0x408bd920&&(!activity||reg(0)!=activity))return;
 if(++count>12000)return;
 uint32_t r[4];for(unsigned i=0;i<4;i++)r[i]=reg(i);
 if(p->pc==0x18c738||p->pc==0x18c76a)handle=r[0];
 if(!handle)return;
 uint32_t port=word(handle+4), state=word(port+8);
 struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);
 fprintf(out,"{\"kind\":\"%s\",\"pc\":%u,\"host_ns\":%llu,\"r\":[%u,%u,%u,%u],\"handle\":%u,\"port\":%u,\"state\":%u,\"pool\":[",
 p->name,p->pc,(unsigned long long)ts.tv_sec*1000000000+ts.tv_nsec,r[0],r[1],r[2],r[3],handle,port,state);
 for(unsigned i=0;i<0xc4;i+=4)fprintf(out,"%s%u",i?",":"",word(state+i));
 fprintf(out,"],\"activity\":%u,\"activity_words\":[",activity);
 if(activity)for(unsigned i=0;i<0x40;i+=4)fprintf(out,"%s%u",i?",":"",word(activity+i));
 fprintf(out,"]}\n");
 if(p->pc==0x10e8f2)phase=r[0]?4:1;
 if(p->pc==0x10ec9c)phase=0;
}
static void init(unsigned cpu,void *data) {
 if(cpu!=0)return;
 GArray *rs=qemu_plugin_get_registers();
 for(unsigned i=0;i<rs->len;i++){
  qemu_plugin_reg_descriptor *d=&g_array_index(rs,qemu_plugin_reg_descriptor,i);
  for(unsigned n=0;n<7;n++){char name[3];snprintf(name,sizeof(name),"r%u",n);if(!strcmp(d->name,name))registers[n]=d->handle;}
 }
 g_array_free(rs,TRUE);scratch=g_byte_array_new();
}
static void translate(struct qemu_plugin_tb *tb,void *data) {
 for(size_t i=0;i<qemu_plugin_tb_n_insns(tb);i++){
  struct qemu_plugin_insn *insn=qemu_plugin_tb_get_insn(tb,i);
  uint64_t pc=qemu_plugin_insn_vaddr(insn);
  for(unsigned j=0;j<sizeof(points)/sizeof(points[0]);j++)if(pc==points[j].pc)
   qemu_plugin_register_vcpu_insn_exec_cb(insn,event,QEMU_PLUGIN_CB_R_REGS,(void*)&points[j]);
 }
}
static void finish(void *data) {
 fprintf(out,"{\"kind\":\"trace-end\",\"events\":%u,\"frame_callbacks\":%u,\"truncated\":%s}\n",count,frames,count>12000?"true":"false");fclose(out);
}
QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id,const qemu_info_t *info,int argc,char **argv){
 if(argc!=1||strncmp(argv[0],"out=",4)||strcmp(info->target_name,"arm"))return -1;
 out=fopen(argv[0]+4,"wx");if(!out)return -1;setvbuf(out,NULL,_IOLBF,0);
 qemu_plugin_register_vcpu_init_cb(id,init,NULL);
 qemu_plugin_register_vcpu_tb_trans_cb(id,translate,NULL);
 qemu_plugin_register_atexit_cb(id,finish,NULL);return 0;
}
