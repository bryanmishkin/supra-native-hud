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
 u32 frames, ticks, divider, limit;             /* 10..1c */
 u32 property, wrappers[3], bitmaps[3], pixels[3]; /*20..44 */
 u32 owners[3], held[3], zero;                  /*48..60 */
 u32 allocations, frees, owned_bytes, live_gpu_images, private_owners; /*64..74*/
 u32 error, cleanup_count, starts, displayed_frame, gpu_recreates; /*78..88*/
 u32 active, inactive, inactive_usecount, last_return, reentrant, tick_progress; /*8c..9c*/
 u32 tick_entries, tick_returns, control_entries, last_event, last_data, native_tls;
 u32 observer_a, observer_b, observer_c, observer_count;
};
_Static_assert(sizeof(struct State)<=0xcc,"extended object state overflow");
extern const u8 base_rgba[BYTES];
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
 if(pending){s->error=13;target_phase=4;}

 s->phase=target_phase;s->cleanup_count++;s->reentrant=0;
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
 s->frames=0;s->ticks=0;s->tick_progress=0;s->divider=TICK_DIVIDER;s->limit=FRAME_LIMIT;s->phase=1;s->starts++;
 return 1;
}
static void rect(u8 *p,u32 x,u32 y,u32 w,u32 h,u8 c) {
 for(u32 yy=y;yy<y+h;yy++)for(u32 xx=x;xx<x+w;xx++){
  u32 a=(yy*W+xx)*4;p[a]=c;p[a+1]=c;p[a+2]=c;p[a+3]=255;
 }
}
static void draw(u32 pixels,u32 frame) {
 u8 *p=(u8 *)pixels;
 for(u32 i=0;i<BYTES;i++)p[i]=base_rgba[i];
 /* Exact host-verifiable 16-bit counter and moving bar; all base artwork is
  * generated outside proprietary assets and embedded in this research image. */
 rect(p,20,116,168,14,0);
 for(u32 bit=0;bit<16;bit++) rect(p,20+bit*10,119,8,8,((frame>>bit)&1)?95:0);
 rect(p,20,8,328,16,0);
 rect(p,20+(frame%32)*10,8,8,16,95);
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
 if(s->phase==4){cleanup(s,3);return;}
 /* Some diagnostic paths update the widget directly, bypassing its virtual
  * control callback. A fresh factory command is still observable as dirty. */
 if((s->phase==2 || s->phase==3) && !s->private_owners && ((u8 *)widget)[0x1d]) {
  s->phase=0;s->error=0;
 }
 if((s->phase==1 || s->phase==5) && (((u8 *)widget)[0x1c]!=1 || ((u8 *)widget)[0x18]!=0x5c || ((u8 *)widget)[0x1d])) cleanup(s,0);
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
 if(((u8 *)widget)[0x1c]!=1 || ((u8 *)widget)[0x18]!=0x5c)return;
 if(s->phase==0 && !init(s,widget))return;
#ifdef YIELD_HUD_CC
 if(s->phase==1 || s->phase==5) {
  /* Yield only this diagnostic bitmap's two child nodes, retaining binding,
   * owners and buffers. Native298314 hides these same nodes on diagnosticSTOP. */
  u32 blocked=s->observer_a!=0 || !s->observer_b || s->observer_c!=0;
  if(blocked && s->phase==1) {
   CALL1(0x19fcfdu,widget);
   ((u8 *)WORD(widget+0x28))[0x36]=0;
   ((u8 *)WORD(widget+0x2c))[0x36]=0;
   s->phase=5;s->tick_progress=0;
  } else if(!blocked && s->phase==5) {
   CALL1(0x19fcfdu,widget);
   ((u8 *)WORD(widget+0x28))[0x36]=0;
   ((u8 *)WORD(widget+0x2c))[0x36]=1;
   s->phase=1;s->tick_progress=0;
  }
 }
#endif
 if(s->phase!=1)return;
 if(s->frames>=s->limit){cleanup(s,2);return;}
 s->ticks++;
 if(++s->tick_progress<s->divider)return;
 s->tick_progress=0;
 if(s->frames==FAULT_AT_FRAME){fail(s,12);return;}
 u32 k=1+(s->frames&1),wrapper=s->wrappers[k];
 s->active=WORD(s->property+0x34);s->inactive=wrapper;s->inactive_usecount=WORD(wrapper+0x10);
 if(s->active==wrapper || s->inactive_usecount!=1 || WORD(wrapper+0x24)!=s->bitmaps[k]){fail(s,9);return;}
 CALL1(0x19fb75u,widget);
 if(CALL1(0x365ce0u,wrapper)!=1){fail(s,10);return;}
 draw(s->pixels[k],s->frames);
 s->last_return=CALL1(0x365bd0u,wrapper);
 if(s->last_return!=1){fail(s,11);return;}
 s->gpu_recreates++;
 assign(widget,s->property,&s->owners[k],tls);
 s->displayed_frame=s->frames;s->frames++;
}
__attribute__((used)) void native_control_impl(u32 widget,u32 event,u32 data,u32 tls) {
 struct State *s=state(widget);
 s->native_tls=tls;
 if(s->magic==MAGIC){s->control_entries++;s->last_event=event;s->last_data=data;}
 if(s->magic==MAGIC && event==0xae) {
  if(s->private_owners)cleanup(s,0);
  if(!s->private_owners){s->phase=0;s->error=0;}
 }
 CALL3(0x297fffu,widget,event,data);
}
