/* Isolated emulator research component. No physical receiver deployment.
 * Runs as a native TestBmpHUD tick/control wrapper in the unchanged UI task.
 * Original bitmap remains untouched. Two independently owned factory bitmap
 * allocations supply custom frames; only the inactive GPU resource is rebuilt.
 */
typedef unsigned int u32;
typedef unsigned char u8;
#ifndef FRAME_LIMIT
#define FRAME_LIMIT 300
#endif
#ifndef TICK_DIVIDER
#define TICK_DIVIDER 6
#endif
#ifndef FAULT_AT_FRAME
#define FAULT_AT_FRAME 0xffffffffu
#endif
#define W 408
#define H 132
#define BYTES (W*H*4)
#define MAGIC 0x33445548u
/* GHS r4 is the native TLS pointer, unlike AAPCS general callee-save r4.
 * Entry trampolines capture it before Clang; each outgoing call reinstates it. */
extern u32 native_call3(u32 target,u32 a,u32 b,u32 c,u32 tls);
__asm__(".text\n.arm\n.balign 4\n.global native_call3\n.type native_call3,%function\nnative_call3:\n"
        "push {r4-r11,lr}\nsub sp,sp,#4\nldr r4,[sp,#40]\nmov ip,r0\nmov r0,r1\nmov r1,r2\nmov r2,r3\nblx ip\n"
        "add sp,sp,#4\npop {r4-r11,lr}\nbx lr\n.size native_call3,.-native_call3\n"
        ".global native_tick\n.type native_tick,%function\nnative_tick:\nmov r1,r4\nb native_tick_impl\n.size native_tick,.-native_tick\n"
        ".global native_control\n.type native_control,%function\nnative_control:\nmov r3,r4\nb native_control_impl\n.size native_control,.-native_control\n");
#define CALL1(a,x) native_call3((u32)(a),(u32)(x),0,0,tls)
#define CALL2(a,x,y) native_call3((u32)(a),(u32)(x),(u32)(y),0,tls)
#define CALL3(a,x,y,z) native_call3((u32)(a),(u32)(x),(u32)(y),(u32)(z),tls)
#define WORD(a) (*(u32 *)(a))
struct State {
 u32 magic, version, widget, phase;             /* 00..0c */
 u32 frames, ticks, cleanup_pending, cleanup_target; /* 10..1c */
 u32 property, wrappers[3], bitmaps[3], pixels[3]; /*20..44 */
 u32 owners[3], held[3], zero;                  /*48..60 */
 u32 allocations, frees, owned_bytes, live_gpu_images, private_owners; /*64..74*/
 u32 error, cleanup_count, starts, displayed_frame, gpu_recreates; /*78..88*/
 u32 active, inactive, inactive_usecount, last_return, reentrant, tick_progress; /*8c..9c*/
 u32 tick_entries, tick_returns, control_entries, last_event, last_data, native_tls;
 u32 observer_a, observer_b, observer_c, observer_count;
};
_Static_assert(sizeof(struct State)<=0xcc,"extended object state overflow");
/* No embedded artwork. All pixels originate in accepted external B00E data.
 * The mailbox owns a copy, never a retained native resource pointer. One
 * nonblocking lock covers publication and tick consumption; busy updates are
 * explicitly counted. Accepted upload and tick TLS identities are observed. */
#define CAPACITY 81920u
#define STALE_TICKS 120u
struct Mailbox {
 u32 magic,lock,generation,consumed,valid,age,app,id,length;
 u32 accepted,rejected,busy,removed,decoded,decode_freed,shown,hidden;
 u32 upload_tls,tick_tls,last_slot,last_width_height,last_kind,remove_tls;
 u32 last_status,owner_vtable,controller,cleanup_generation;
 u8 *bytes;u32 buffer_allocations,buffer_frees;
 u32 remove_pending,remove_requests,remove_batches,cleanup_pending,cleanup_blocked_uploads;
 u32 warning_resume_pending,warning_resume_generation,warning_resume_previous,warning_resume_count;
};
/* The stock RIC owner is normally statically constructed at2054718. This
 * modified application instead lets its original constructor allocate a larger
 * native object, with this owned tail. The old singleton location holds only
 * its published pointer; the original getter is replaced accordingly. */
#define RIC_OWNER_SIZE 0x19dba8u
#define mailbox (*(struct Mailbox*)(WORD(0x2054718u)+RIC_OWNER_SIZE))
_Static_assert(sizeof(struct Mailbox)==156,"mailbox size");
__attribute__((used)) u32 native_parent_construct_impl(u32 ignored,u32 tls){
 (void)ignored;
 /* Same native graphics allocator as the proven component-owned wrappers.
  * Original constructor constructs in provided, correctly sized storage. */
 u32 parent=CALL1(0x138640u,RIC_OWNER_SIZE+sizeof(struct Mailbox));
 if(!parent)return 0;
 if(CALL1(0x1a75e1u,parent)!=parent){CALL1(0x13866cu,parent);return 0;}
 struct Mailbox *m=(struct Mailbox*)(parent+RIC_OWNER_SIZE);
 for(u32 i=0;i<sizeof(*m);i++)((u8*)m)[i]=0;
 m->magic=0x58444233;WORD(0x2054718u)=parent;
 return parent;
}
__asm__(".text\n.thumb\n.balign 4\n.global native_parent_construct\n.type native_parent_construct,%function\n.thumb_func\nnative_parent_construct:\nmov r1,r4\nb.w native_parent_construct_impl\n.size native_parent_construct,.-native_parent_construct\n"
 ".global native_parent_get\n.type native_parent_get,%function\n.thumb_func\nnative_parent_get:\nmovw r0,#0x4718\nmovt r0,#0x205\nldr r0,[r0]\nbx lr\n.size native_parent_get,.-native_parent_get\n.arm\n");
extern u32 native_call4(u32,u32,u32,u32,u32,u32);
__asm__(".text\n.arm\n.balign 4\n.global native_call4\n.type native_call4,%function\nnative_call4:\n"
 "push {r4-r11,lr}\nsub sp,sp,#4\nldr r4,[sp,#44]\nmov ip,r0\nmov r0,r1\nmov r1,r2\nmov r2,r3\nldr r3,[sp,#40]\nblx ip\n"
 "add sp,sp,#4\npop {r4-r11,lr}\nbx lr\n.size native_call4,.-native_call4\n"
 ".thumb\n.balign 4\n.global native_commit\n.type native_commit,%function\n.thumb_func\nnative_commit:\nmov r3,r4\nb.w native_commit_impl\n.size native_commit,.-native_commit\n"
 ".global native_remove\n.type native_remove,%function\n.thumb_func\nnative_remove:\nmov r2,r4\nb.w native_remove_impl\n.size native_remove,.-native_remove\n.arm\n");
static int take(void){return __atomic_exchange_n(&mailbox.lock,1,__ATOMIC_ACQUIRE)==0;}
static void give(void){__atomic_store_n(&mailbox.lock,0,__ATOMIC_RELEASE);}
static int source_owner(u32 app){
 return app==WORD(0x2054718u)+0xcf078u && WORD(app)==0x61a32cu;
}
/* Called with the mailbox lock. Exchange cannot lose a removal published
 * concurrently: a later bit stays pending for the next lock owner. A fresh
 * upload drains older removals BEFORE publishing its new generation. */
static void apply_removals(void){
 u32 mask=__atomic_exchange_n(&mailbox.remove_pending,0,__ATOMIC_ACQ_REL);
 if(!mask)return;
 mailbox.remove_batches++;
 if(mailbox.id>=0x01000008 && mailbox.id<=0x01000009 &&
    (mask&(1u<<(mailbox.id-0x01000008)))){
  mailbox.valid=0;mailbox.removed++;
 }
}
static void record_warning_return(struct State *s){
 if(mailbox.warning_resume_pending){
  mailbox.warning_resume_generation=mailbox.generation;
  mailbox.warning_resume_previous=s->displayed_frame;
  mailbox.warning_resume_count++;mailbox.warning_resume_pending=0;
 }
}
static int rle_valid(const u8 *b,u32 n){
 u32 i=0,pixels=0;
 while(pixels<W*H){
  if(i>=n)return 0;
  u32 tag=b[i++],count=tag&127,bytes=(tag&128)?4:count*4;
  if(!count || pixels+count>W*H || bytes>n-i)return 0;
  pixels+=count;i+=bytes;
 }
 if(n!=i+8-i%8)return 0;
 for(;i<n;i++)if(b[i])return 0;
 return 1;
}
__attribute__((used)) u32 native_commit_impl(u32 app,u32 id,u32 kind,u32 tls){
 mailbox.last_status=0x1001;mailbox.upload_tls=tls;
 u32 result=CALL3(0x2b9f89u,app,id,kind);
 mailbox.last_status=result;
 /* This call site is after native parser, owner admission and conversion.
  * Guard actual List class, admitted bitmap kind and experiment IDs. */
 if(result || !source_owner(app) || kind!=1 || (id!=0x01000008 && id!=0x01000009))return result;
 if(!take()){mailbox.busy++;return result;}
 apply_removals();
 if(__atomic_load_n(&mailbox.cleanup_pending,__ATOMIC_ACQUIRE)){
  mailbox.cleanup_blocked_uploads++;give();return result;
 }
 mailbox.last_status=result;mailbox.upload_tls=tls;mailbox.owner_vtable=WORD(app);
 u32 controller=WORD(app+0x114),slot=CALL2(0x2beec9u,controller,id);
 mailbox.controller=controller;mailbox.last_slot=slot;
 if(slot){mailbox.last_width_height=WORD(slot+0x14);mailbox.last_kind=WORD(slot+4);}
 if(!slot || WORD(slot+4)!=1 || WORD(slot+0xc)!=2 || WORD(slot+0x14)!=((H<<16)|W) ||
    WORD(slot+0x18)>CAPACITY || WORD(slot+0x18)>WORD(slot+0x1c) ||
    !rle_valid((u8*)(slot+0x20),WORD(slot+0x18))){mailbox.rejected++;give();return result;}
 if(!mailbox.bytes){
  mailbox.bytes=(u8*)CALL1(0x138640u,CAPACITY);
  if(!mailbox.bytes){mailbox.rejected++;give();return result;}
  mailbox.buffer_allocations++;
 }
 mailbox.length=WORD(slot+0x18);
 for(u32 i=0;i<mailbox.length;i++)mailbox.bytes[i]=((u8*)slot)[0x20+i];
 mailbox.app=app;mailbox.id=id;mailbox.age=0;mailbox.valid=1;
 mailbox.accepted++;mailbox.generation++;give();return result;
}
__attribute__((used)) u32 native_remove_impl(u32 app,u32 id,u32 tls){
 u32 result=CALL2(0x2ba351u,app,id);
 if(!result && source_owner(app) && id>=0x01000008 && id<=0x01000009){
  mailbox.remove_tls=tls;
  __atomic_fetch_add(&mailbox.remove_requests,1,__ATOMIC_RELAXED);
  __atomic_fetch_or(&mailbox.remove_pending,1u<<(id-0x01000008),__ATOMIC_RELEASE);
  if(take()){apply_removals();give();}
 }
 return result;
}
static struct State *state(u32 w) { return (struct State *)(w+0x30); }
static void prepare(u32 prop,u32 tls) {
 u32 vt=WORD(prop+4);
 if (!CALL1(WORD(vt+0x74),prop)) CALL1(WORD(vt+0x64),prop);
}
static void assign(u32 widget,u32 prop,u32 *owner,u32 tls) {
 CALL1(0x19fcfdu,widget);
 CALL2(0x2141e3u,prop+0x34,owner);
 prepare(prop,tls);
}
static void cleanup(struct State *s,u32 target_phase) {
 u32 tls=s->native_tls;
 s->cleanup_pending=1;s->cleanup_target=target_phase;s->phase=4;
 __atomic_store_n(&mailbox.cleanup_pending,1,__ATOMIC_RELEASE);
 if (s->reentrant) return;
 s->reentrant=1;
 CALL1(0x19fb75u,s->widget);
 if (s->owners[0] && s->property) assign(s->widget,s->property,&s->owners[0],tls);
 /* Shared-pointer and GPU-use ownership are released independently. Native
  * current/previous property references remain responsible for in-flight use. */
 u32 pending=0;
 for (u32 i=0;i<3;i++) {
  if(s->held[i]) {
   s->last_return=CALL1(0x366d38u,s->wrappers[i]);
   /* The native routine consumes the hold even if final GPU destruction fails. */
   s->held[i]=0;if(s->live_gpu_images)s->live_gpu_images--;
   if(s->last_return!=1)pending|=1u<<i;
  } else if(s->owners[i] && WORD(s->wrappers[i]+0x10)==0 && WORD(s->wrappers[i]+0x20)) {
   /* Retry only quarantined GPU destruction, never decrement an absent hold. */
   s->last_return=CALL1(0x365ce0u,s->wrappers[i]);
   if(s->last_return!=1)pending|=1u<<i;
  }
 }
 for (u32 i=3;i>0;i--) {
  u32 k=i-1;
  if(s->owners[k] && !(pending&(1u<<k))) {
   CALL2(0x2141e3u,&s->owners[k],&s->zero);
   if(s->private_owners)s->private_owners--;
   if(k){s->frees++;if(s->owned_bytes>=BYTES+0x2c)s->owned_bytes-=BYTES+0x2c;}
  }
 }
 if(pending)s->error=13;
 s->reentrant=0;
 if(take()){
  apply_removals();
  mailbox.valid=0;mailbox.length=0;mailbox.consumed=mailbox.generation;
  mailbox.warning_resume_pending=0;
  mailbox.cleanup_generation=mailbox.generation;
  if(mailbox.bytes){
   for(u32 j=0;j<CAPACITY;j++)mailbox.bytes[j]=0;
   CALL1(0x13866cu,mailbox.bytes);mailbox.bytes=0;mailbox.buffer_frees++;
  }
  /* Completion is published only under the lock, after ALL experiment-owned
   * storage/holds are gone. Otherwise normal native ticks retry phase4. */
  if(!pending && !s->private_owners && !s->live_gpu_images && !s->owned_bytes && !mailbox.bytes){
   __atomic_store_n(&mailbox.cleanup_pending,0,__ATOMIC_RELEASE);
   s->cleanup_pending=0;s->phase=s->cleanup_target;s->cleanup_count++;
  }
  give();
 }
}
static void fail(struct State *s,u32 error) {
 u32 tls=s->native_tls;
 s->error=error;cleanup(s,3);
 /* Fail closed through the captured native selector itself. Consume our dirty
  * flag now, so it cannot be mistaken for a fresh external START next tick. */
 ((u8 *)s->widget)[0x1c]=0;((u8 *)s->widget)[0x1d]=1;
 CALL1(0x297fe3u,s->widget);
}
static int init(struct State *s,u32 widget) {
 u32 tls=s->native_tls;
 s->widget=widget;s->property=WORD(widget+0x24);s->zero=0;
 if(!s->property) {fail(s,1);return 0;}
 s->wrappers[0]=WORD(s->property+0x34);
 if(!s->wrappers[0]) {fail(s,2);return 0;}
 s->bitmaps[0]=WORD(s->wrappers[0]+0x24);
 if(!s->bitmaps[0] || WORD(s->bitmaps[0]+0x18)!=W || WORD(s->bitmaps[0]+0x1c)!=H){fail(s,3);return 0;}
 s->pixels[0]=WORD(s->bitmaps[0]+0x14);
 CALL1(0x19fb75u,widget);
 CALL2(0x2141e3u,&s->owners[0],&s->wrappers[0]);s->private_owners++;
 if(CALL1(0x366ce0u,s->wrappers[0])!=1){fail(s,4);return 0;}
 s->held[0]=1;s->live_gpu_images++;
 for(u32 i=1;i<3;i++) {
  u32 name=CALL1(0x298331u,i==1?0x5d:0x5f);
  u32 provider=WORD(widget+0x10);
  u32 bitmap=CALL2(0x2e9de4u,provider,name);
  if(!bitmap || WORD(bitmap+0x18)!=W || WORD(bitmap+0x1c)!=H){fail(s,5);return 0;}
  /* Match native provider ownership transfer: detach cache, wrapper owns bitmap. */
  CALL3(0x2e9decu,provider,name,0);
  s->bitmaps[i]=bitmap;s->pixels[i]=WORD(bitmap+0x14);
  u32 wrapper=CALL1(0x138640u,0x2c);
  if(!wrapper){CALL1(0x2976a1u,bitmap);fail(s,6);return 0;}
  s->wrappers[i]=wrapper;
  CALL1(0x365a4cu,wrapper);
  if(CALL3(0x365b48u,wrapper,bitmap,0x2976a1u)!=1){
   /* Bind rejects before storing bitmap if a GPU handle already exists. */
   CALL2(0x365aa0u,wrapper,1);CALL1(0x2976a1u,bitmap);
   s->wrappers[i]=0;s->bitmaps[i]=0;s->pixels[i]=0;fail(s,7);return 0;
  }
  CALL2(0x2141e3u,&s->owners[i],&s->wrappers[i]);s->private_owners++;
  s->allocations++;s->owned_bytes+=BYTES+0x2c;
  if(CALL1(0x366ce0u,wrapper)!=1){fail(s,8);return 0;}
  s->held[i]=1;s->live_gpu_images++;
 }
 s->frames=0;s->ticks=0;s->tick_progress=0;s->cleanup_pending=0;s->cleanup_target=0;s->phase=1;s->starts++;
 return 1;
}
__attribute__((used)) void native_tick_impl(u32 widget,u32 tls) {
 struct State *s=state(widget);
 s->native_tls=tls;
 if(!s->magic) {s->magic=MAGIC;s->version=1;s->widget=widget;}
 if(s->magic!=MAGIC)return;
 s->tick_entries++;
#ifdef OBSERVE_HUD_CC
 /* Slot4 is HmiCcHud_ReqShow/Hide. The native2D visibility updater stores
  * getter1a5c00(slot) directly into getter1a5bf4(slot)->visible(+0x36). */
 s->observer_a=CALL1(0x1a5c01u,4);
 s->observer_b=CALL1(0x1a5bf5u,4);
 s->observer_c=s->observer_b ? ((u8 *)s->observer_b)[0x36] : 0xff;
 s->observer_count++;
#endif
#ifdef OBSERVE_CHECK_CONTROL
 /* General CheckControl publisher events; getter leaves sentinel unchanged
  * if no cached event exists. Observation only, no guessed priority writes. */
 s->observer_a=0xff;s->observer_b=0xff;s->observer_c=0xffff;
 CALL2(0x191185u,&s->observer_a,0x166);
 CALL2(0x191185u,&s->observer_b,0x1fd);
 CALL2(0x191185u,&s->observer_c,0xb9);
 s->observer_count++;
#endif
 if(s->phase==4 || s->cleanup_pending)cleanup(s,s->cleanup_target);
 /* Some diagnostic paths update the widget directly, bypassing its virtual
  * control callback. A fresh factory command is still observable as dirty. */
 if((s->phase==2 || s->phase==3) && !s->private_owners && ((u8 *)widget)[0x1d]) {
  s->phase=0;s->error=0;
 }
 if(!s->cleanup_pending &&
    (((s->phase==1 || s->phase==5) && (((u8 *)widget)[0x1c]!=1 || ((u8 *)widget)[0x18]!=0x5c || ((u8 *)widget)[0x1d])) ||
     (((u8 *)widget)[0x1d] && (((u8 *)widget)[0x1c]!=1 || ((u8 *)widget)[0x18]!=0x5c))))cleanup(s,0);
#ifdef SPLIT_ORIGINAL_TICK
 /* Diagnostic equivalent of exact008 0x297fe2..0x297ffc. */
 s->last_return=0x101;
 if(((u8 *)widget)[0x1d]==1) {
  s->last_return=0x102;
  CALL1(0x19fcfdu,widget);
  s->last_return=0x103;
  CALL1(0x29803du,widget);
  s->last_return=0x104;
  ((u8 *)widget)[0x1d]=0;
 }
 s->last_return=0x105;
#else
 CALL1(0x297fe3u,widget); /* Original tick handles factory selection and STOP. */
#endif
 s->tick_returns++;
 if(s->cleanup_pending || s->phase==4)return;
 /* Even an unselected widget services queued removals. */
 if(__atomic_load_n(&mailbox.remove_pending,__ATOMIC_ACQUIRE) && take()){
  apply_removals();give();
 }
 if(((u8 *)widget)[0x1c]!=1 || ((u8 *)widget)[0x18]!=0x5c)return;
 if(s->phase==0 && !init(s,widget))return;
 if(s->phase!=1 && s->phase!=5)return;
 if(!take())return;
 apply_removals();
 mailbox.tick_tls=tls;
 if(mailbox.age<0xffffffffu)mailbox.age++;
 u32 blocked=s->observer_a!=0 || !s->observer_b || s->observer_c!=0;
 u32 stale=!mailbox.valid || mailbox.age>=STALE_TICKS;
 if(blocked || stale){
  if(blocked)mailbox.warning_resume_pending=1;
  CALL1(0x19fcfdu,widget);
  ((u8 *)WORD(widget+0x28))[0x36]=0;((u8 *)WORD(widget+0x2c))[0x36]=0;
  s->phase=5;mailbox.hidden=blocked?2:1;give();return;
 }
 s->ticks++;
 if(mailbox.generation==mailbox.consumed){
  /* Resume after factory handoff only with a still-fresh displayed image. */
  if(s->phase==5 && mailbox.shown){
   CALL1(0x19fcfdu,widget);((u8*)WORD(widget+0x2c))[0x36]=1;
   s->phase=1;mailbox.hidden=0;
   record_warning_return(s);
  }
  give();return;
 }
 u32 k=1+(s->frames&1),wrapper=s->wrappers[k];
 s->active=WORD(s->property+0x34);s->inactive=wrapper;s->inactive_usecount=WORD(wrapper+0x10);
 if(s->active==wrapper || s->inactive_usecount!=1 || WORD(wrapper+0x24)!=s->bitmaps[k]){give();fail(s,9);return;}
 /* Decode from owned encoded bytes in the normal render callback and TLS.
  * The native bitmap destructor dispatches its own pixel-release callback. */
 u32 bitmap=native_call4(0x257e89u,(u32)mailbox.bytes,W,H,mailbox.length,tls);
 if(!bitmap){give();fail(s,14);return;}
 mailbox.decoded++;
 if(WORD(bitmap+0x18)!=W || WORD(bitmap+0x1c)!=H || !WORD(bitmap+0x14)){
  CALL1(0x2976a1u,bitmap);mailbox.decode_freed++;give();fail(s,15);return;
 }
 CALL1(0x19fb75u,widget);
 if(CALL1(0x365ce0u,wrapper)!=1){CALL1(0x2976a1u,bitmap);mailbox.decode_freed++;give();fail(s,10);return;}
 u8 *from=(u8*)WORD(bitmap+0x14),*to=(u8*)s->pixels[k];
 for(u32 i=0;i<BYTES;i+=4){to[i]=from[i+2];to[i+1]=from[i+1];to[i+2]=from[i];to[i+3]=from[i+3];}
 CALL1(0x2976a1u,bitmap);mailbox.decode_freed++;
 s->last_return=CALL1(0x365bd0u,wrapper);
 if(s->last_return!=1){give();fail(s,11);return;}
 s->gpu_recreates++;
 assign(widget,s->property,&s->owners[k],tls);
 record_warning_return(s);
 ((u8*)WORD(widget+0x28))[0x36]=0;((u8*)WORD(widget+0x2c))[0x36]=1;
 mailbox.consumed=mailbox.generation;mailbox.shown++;mailbox.hidden=0;
 s->phase=1;s->displayed_frame=mailbox.consumed;s->frames++;give();
}
__attribute__((used)) void native_control_impl(u32 widget,u32 event,u32 data,u32 tls) {
 struct State *s=state(widget);
 s->native_tls=tls;
 if(s->magic==MAGIC){s->control_entries++;s->last_event=event;s->last_data=data;}
 CALL3(0x297fffu,widget,event,data);
 /* Inspect the original control's resulting selection, including STOP with
  * a queued input but no initialized GPU owners. Never erase pending cleanup
  * just because the GPU-side release has already finished. */
 if(s->magic==MAGIC && event==0xae &&
    (s->private_owners || s->cleanup_pending || ((u8*)widget)[0x1c]!=1 || ((u8*)widget)[0x18]!=0x5c))cleanup(s,0);
}
