"""Bounded observation of the FP external-interrupt configuration and delivery.

Register names are deliberately numeric until the native setup is resolved.
No register value, interrupt, edge ordering or native instruction is changed.
"""


def transform(source):
    point = 'static uint64_t vec_read(void *o, hwaddr a, unsigned z)'
    assert source.count(point) == 1
    helper = r'''
static void fp_ready_observe(MiniKss *s, const char *kind, uint32_t address, uint32_t value, unsigned size)
{
    const char *path=getenv("SUPRA_FP_READY_LOG");
    static FILE *f; static unsigned count;
    if (!path) return;
    if (!f) { f=fopen(path,"wx"); if(!f) abort(); setvbuf(f,NULL,_IOLBF,0); }
    if (++count>4096) { if(count==4097) fprintf(f,"{\"truncated\":true}\n"); return; }
    struct timespec ht; clock_gettime(CLOCK_MONOTONIC,&ht);
    fprintf(f,"{\"kind\":\"%s\",\"host_ns\":%lld,\"fp_ns\":%lld,\"pc\":%u,\"address\":%u,\"value\":%u,\"size\":%u,\"r00\":%u,\"r04\":%u,\"r08\":%u,\"r0c\":%u,\"r14\":%u,\"r18\":%u,\"ready_level\":%d,\"irq97_pending\":%u,\"irq97_held\":%u,\"irq97_handler\":%u,\"irq97_level\":%u,\"irc_enable\":%u,\"link_wait\":%d}\n",
        kind,(long long)ht.tv_sec*1000000000+ht.tv_nsec,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),kss_pc(s),address,value,size,
        reg32(s,0xB0620000u),reg32(s,0xB0620004u),reg32(s,0xB0620008u),reg32(s,0xB062000Cu),reg32(s,0xB0620014u),reg32(s,0xB0620018u),
        s->link.rdylv,s->pend[97],s->held[97],reg32(s,0xB0400090u+4*97),s->reg[0x4008B0+97],reg32(s,0xB0400C98u),s->link.wait);
}
'''
    source = source.replace(point, helper+point)
    point = '    s->held[n] = 1; s->nirq[n]++; irc_update(s);'
    assert source.count(point) == 1
    source = source.replace(point, '    if(n==97) fp_ready_observe(s,"irq-taken-before",0,0,0);\n'+point)
    point = 'static void kss_write(MiniKss *s, uint32_t a, uint64_t v, unsigned z)\n{\n'
    assert source.count(point) == 1
    source = source.replace(point, point+'''    if(a>=0xB0620000u && a<0xB0620020u) {
        /* The unrelated bit9 periodic handler can exhaust a bounded trace.
         * Keep every ready-bit clear; retain other configuration changes. */
        static uint32_t values[32]; static unsigned char seen[32];
        unsigned offset=a-0xB0620000u;
        if(a==0xB0620010u ? ((uint32_t)v & (1u<<28)) : (!seen[offset] || values[offset]!=(uint32_t)v))
            fp_ready_observe(s,"external-write-before",a,(uint32_t)v,z);
        seen[offset]=1; values[offset]=(uint32_t)v;
    }
''')
    point = '                        s->link.rdylv = lv; stl_le_p(s->reg + 0x62000C, reg32(s, 0xB062000Cu) | 1u << rb); irc_set(s, 69 + rb, 1);'
    if point not in source:
        point=point.replace('irc_set(s, 69 + rb, 1);','irc_set(s,69+rb,(reg32(s,0xB0620000u)>>rb)&1);')
    assert source.count(point) == 1
    source = source.replace(point, '                        fp_ready_observe(s,"ready-edge-before",0,(uint32_t)lv,0);\n'+point)
    return source
