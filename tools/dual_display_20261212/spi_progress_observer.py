"""Bounded, read-only peripheral observations for startup ordering.

No receiver bytes, returned values, flags, IRQs or queue order are changed.
Observation may perturb host scheduling; acceptance must run without it.
"""


def fp(source):
    point = 'static void spi_irq(MiniKss *s, int u)'
    helper = r'''
static void startup_fp_spi(MiniKss *s, const char *kind, uint32_t a, uint64_t v)
{
    const char *path=getenv("SUPRA_STARTUP_FP_SPI");
    if(!path)return;
    struct Spi *p=&s->spi[kss_linku];
    static FILE *f;static unsigned count;
    if(!f){f=fopen(path,"wx");if(!f)abort();setvbuf(f,NULL,_IOLBF,0);}
    if(++count>20000){if(count==20001)fprintf(f,"{\"truncated\":true}\n");return;}
    struct timespec ht;clock_gettime(CLOCK_MONOTONIC,&ht);
    fprintf(f,"{\"kind\":\"%s\",\"host_ns\":%lld,\"ns\":%lld,\"pc\":%u,\"address\":%u,\"value\":%llu,\"on\":%d,\"left\":%d,\"rx\":%d,\"tx\":%d,\"rxnew\":%d,\"rdy\":%lld,\"stat\":%u,\"stata\":%u,\"en\":%u,\"ena\":%u,\"threshold\":%u,\"link_wait\":%d,\"ready\":%d}\n",
      kind,(long long)ht.tv_sec*1000000000+ht.tv_nsec,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),kss_pc(s),a,(unsigned long long)v,p->on,p->left,p->nrx,p->ntx,p->rxnew,(long long)p->rdy,p->stat,p->stata,reg32(s,0xB0B38018u+0x400*kss_linku),reg32(s,0xB0B38024u+0x400*kss_linku),reg32(s,0xB0B3804Cu+0x400*kss_linku),s->link.wait,s->link.rdylv);
}
'''
    assert source.count(point) == 1
    source = source.replace(point, helper+point)
    point = '    s->spi[u].stata = fa;'
    assert source.count(point) == 1
    source = source.replace(point, point+'\n    if(u==kss_linku) startup_fp_spi(s,"irq-update",0,fa);')
    point = '    if (o >= 0x90 && o < 0xD0) { *v = p->nrx ? p->rx[0] : 0;'
    assert source.count(point) == 1
    source = source.replace(point, '    if(u==kss_linku) startup_fp_spi(s,wr?"access-write":"access-read",a,*v);\n'+point)
    # Writes return above the read-only access point; capture their input too.
    point = 'static int spi_access(MiniKss *s, uint32_t a, uint64_t *v, unsigned z, int wr)\n{'
    assert source.count(point) == 1
    source = source.replace(point, point+'\n    if(wr && a>=0xB0B38000u+0x400*kss_linku && a<0xB0B38400u+0x400*kss_linku) startup_fp_spi(s,"write-before",a,*v);')
    return source


def gp(source):
    point = '    if (n == link_rdypin) {'
    assert source.count(point) == 1
    source = source.replace(point, point + r'''
        if(getenv("SUPRA_STARTUP_GP_PIN")) {
            static FILE*f;static unsigned count;
            if(!f){f=fopen(getenv("SUPRA_STARTUP_GP_PIN"),"wx");if(!f)abort();setvbuf(f,0,_IOLBF,0);}
            if(++count<=12000){struct timespec ht;clock_gettime(CLOCK_MONOTONIC,&ht);
            fprintf(f,"{\"ns\":%lld,\"host_ns\":%lld,\"pc\":%u,\"lr\":%u,\"level\":%d}\n",(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),(long long)ht.tv_sec*1000000000+ht.tv_nsec,cur_pc(),current_cpu?ARM_CPU(current_cpu)->env.regs[14]:0,level);}
            else if(count==12001)fprintf(f,"{\"truncated\":true}\n");
        }
''')
    point = 'static uint32_t spi_stat(struct Spi *p)'
    helper = r'''
static void startup_gp_spi(struct Spi *p, const char *kind, uint32_t a, uint64_t v)
{
    const char *path=getenv("SUPRA_STARTUP_GP_SPI");
    if(!path||p->n!=5)return;
    static FILE *f;static unsigned count;
    if(!f){f=fopen(path,"wx");if(!f)abort();setvbuf(f,NULL,_IOLBF,0);}
    if(++count>20000){if(count==20001)fprintf(f,"{\"truncated\":true}\n");return;}
    struct timespec ht;clock_gettime(CLOCK_MONOTONIC,&ht);
    fprintf(f,"{\"kind\":\"%s\",\"host_ns\":%lld,\"ns\":%lld,\"pc\":%u,\"address\":%u,\"value\":%llu,\"control\":%u,\"mask\":%u,\"status\":%u,\"rx\":%d,\"tx\":%d}\n",
      kind,(long long)ht.tv_sec*1000000000+ht.tv_nsec,(long long)qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL),cur_pc(),a,(unsigned long long)v,p->r[2],p->r[4],p->r[6],p->nrx,p->ntx);
}
'''
    assert source.count(point) == 1
    source = source.replace(point, helper+point)
    point = '    struct Spi *p = o; MiniDig *s = p->s;\n'
    assert source.count(point) == 1
    source = source.replace(point, point+'    startup_gp_spi(p,"write-before",a,v);\n')
    point = '    struct Spi *p = o; MiniDig *s = p->s; uint32_t v = p->r[(a >> 2) & 15];'
    assert source.count(point) == 1
    source = source.replace(point, point+'\n    startup_gp_spi(p,"read-before",a,v);')
    point = 'static void spi_exchange(struct Spi *p, const uint8_t *in, uint8_t *out, int n)\n{'
    assert source.count(point) == 1
    source = source.replace(point, point+'\n    startup_gp_spi(p,"exchange-before",0,n);')
    return source
